"""Read-only local verification of frozen artifacts and fictional-day inference."""
from backend.app.schemas import AnalysisRequest, DailyLogEntry
from backend.app.services.analysis import FrozenAnalyzer, load_verified_inference
from backend.app.services.overview import sample_history


def main():
    inference, artifacts = load_verified_inference()
    print('PASS: approved runtime, original freeze/receipt, frozen artifacts and development checks.')
    day = DailyLogEntry.model_validate(sample_history()[-1].model_dump())
    analyzer = FrozenAnalyzer(lambda: (inference, artifacts))
    result = analyzer.analyze(AnalysisRequest(history_source='sample', observation=day), None)
    print('PASS: fictional sample inference (not a research participant).')
    print(result.model_dump_json(indent=2))
    print('No held-out observations scored. No models fitted or files written.')


if __name__ == '__main__':
    main()
