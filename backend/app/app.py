"""Local application API. Frozen inference only on explicit new or fictional observations."""
from datetime import date
from pathlib import Path
import sqlite3

from fastapi import APIRouter, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse

from .schemas import HealthResponse, OverviewResponse, PatternResponse, DailyLogEntry, DailyLogResponse, AnalysisRequest, AnalysisResponse, ModelReadiness
from .services.overview import Source, Range, LocalReader, build_overview
from .services.patterns import load_patterns
from .services.daily_log import DailyLogStore, configured_db_path, DuplicateDate, MissingDate

from .services.analysis import Analyzer, FrozenAnalyzer, AnalysisUnavailable

API_PREFIX = '/api/project2'
ALLOWED_ORIGINS = [f'http://{host}:{port}' for host in ('localhost','127.0.0.1') for port in (5174,4174,8001)]


def create_app(local_reader: LocalReader | None = None, *, db_path: Path | None = None,
               trusted_hosts: list[str] | None = None, analyzer: Analyzer | None = None) -> FastAPI:
    app = FastAPI(title='SomaMind Project 2 API', version='1.0.0')
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=trusted_hosts or ['localhost','127.0.0.1','testserver'])
    app.add_middleware(
        CORSMiddleware, allow_origins=ALLOWED_ORIGINS,
        allow_credentials=False, allow_methods=['GET','POST','PUT','DELETE'], allow_headers=['Content-Type'],
    )
    store = DailyLogStore(db_path) if db_path is not None else None
    if local_reader is not None and store is not None:
        raise ValueError('Use either a database or an injected overview reader')
    reader = store.list if store else local_reader
    app.state.daily_log = store
    analysis_service = analyzer if analyzer is not None else FrozenAnalyzer()

    @app.middleware('http')
    async def local_protection(request: Request, call_next):
        origin = request.headers.get('origin')
        if request.method in ('POST','PUT','DELETE','PATCH') and origin is not None and origin not in ALLOWED_ORIGINS:
            return JSONResponse({'detail':'Origin not permitted'}, status_code=403)
        if (request.url.path.startswith(f'{API_PREFIX}/daily-log') or request.url.path == f'{API_PREFIX}/analyze') and request.method in ('POST','PUT'):
            if request.headers.get('content-type','').split(';')[0].strip().lower() != 'application/json':
                return JSONResponse({'detail':'JSON body required'}, status_code=415)
        response = await call_next(request)
        if request.url.path.startswith(API_PREFIX):
            response.headers['Cache-Control'] = 'no-store'
        return response

    def require_store():
        if store is None:
            raise HTTPException(status_code=503, detail='Daily log not connected')
        return store

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request, exc):
        # Do not echo raw submitted values (including non-finite numbers).
        detail = [{'loc': list(e['loc']), 'msg': e['msg'], 'type': e['type']} for e in exc.errors()]
        return JSONResponse({'detail':detail}, status_code=422, headers={'Cache-Control':'no-store'})

    @app.exception_handler(DuplicateDate)
    async def duplicate_date(_request, exc):
        return JSONResponse({'detail':str(exc)}, status_code=409, headers={'Cache-Control':'no-store'})

    @app.exception_handler(MissingDate)
    async def missing_date(_request, exc):
        return JSONResponse({'detail':str(exc)}, status_code=404, headers={'Cache-Control':'no-store'})

    @app.exception_handler(sqlite3.Error)
    @app.exception_handler(OSError)
    async def storage_error(_request, _exc):
        return JSONResponse({'detail':'Local storage unavailable'}, status_code=503, headers={'Cache-Control':'no-store'})

    router = APIRouter(prefix=API_PREFIX)

    @router.get('/health', response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse()

    @router.get('/overview', response_model=OverviewResponse)
    def overview(source: Source = 'sample', range: Range = '14') -> OverviewResponse:
        try:
            return build_overview(source, range, reader)
        except ValueError:
            raise HTTPException(status_code=503, detail='Local history unavailable') from None

    @router.get('/patterns', response_model=PatternResponse)
    def patterns() -> PatternResponse:
        try:
            return load_patterns()
        except (OSError, ValueError):
            raise HTTPException(status_code=503, detail='Frozen development profiles unavailable') from None

    @router.get('/daily-log', response_model=DailyLogResponse)
    def daily_log() -> DailyLogResponse:
        try:
            return DailyLogResponse(observations=require_store().list())
        except ValueError:
            raise HTTPException(status_code=503, detail='Local history unavailable') from None

    @router.post('/daily-log', response_model=DailyLogEntry, status_code=201)
    def create_entry(entry: DailyLogEntry) -> DailyLogEntry:
        return require_store().create(entry)

    @router.put('/daily-log/{original_date}', response_model=DailyLogEntry)
    def update_entry(original_date: date, entry: DailyLogEntry) -> DailyLogEntry:
        return require_store().update(original_date, entry)

    @router.delete('/daily-log/{original_date}', status_code=204)
    def remove_entry(original_date: date) -> Response:
        require_store().delete(original_date)
        return Response(status_code=204)

    @router.get('/model-readiness', response_model=ModelReadiness)
    def model_readiness() -> ModelReadiness:
        return analysis_service.readiness()

    @router.post('/analyze', response_model=AnalysisResponse)
    def analyze(body: AnalysisRequest) -> AnalysisResponse:
        try:
            return analysis_service.analyze(body, reader)
        except AnalysisUnavailable as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from None

    app.include_router(router)
    return app


app = create_app(db_path=configured_db_path(), trusted_hosts=['localhost','127.0.0.1'])
