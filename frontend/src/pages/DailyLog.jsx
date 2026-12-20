import {useEffect,useRef,useState} from 'react'
import {getDailyLog,createDailyEntry,updateDailyEntry,deleteDailyEntry} from '../services/api.js'
import {blankEntry,entryToForm,parseEntry,mutationError,localToday,MIN_LOG_DATE,MAX_LOG_STEPS} from '../dailyLog.js'
import {dateLabel,metricNumber} from '../overview.js'
import {pageHref} from '../navigation.js'
import './DailyLog.css'

export default function DailyLog() {
  const [form,setForm]=useState(()=>blankEntry())
  const [original,setOriginal]=useState(null)
  const [attempt,setAttempt]=useState(0)
  const [result,setResult]=useState(null)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [success,setSuccess]=useState('')
  const [deleteTarget,setDeleteTarget]=useState(null)
  const formRef=useRef(null)
  const active=result?.attempt===attempt?result:null
  const rows=active?.data?.observations
  useEffect(()=>{
    const controller=new AbortController()
    getDailyLog({signal:controller.signal}).then(data=>{if(!controller.signal.aborted)setResult({attempt,data})})
      .catch(()=>{if(!controller.signal.aborted)setResult({attempt,error:true})})
    return ()=>controller.abort()
  },[attempt])

  function resetForm(){
    setForm(blankEntry());setOriginal(null);setError('');setDeleteTarget(null)
  }
  function edit(row){
    setForm(entryToForm(row));setOriginal(row.date);setError('');setSuccess('');setDeleteTarget(null)
    formRef.current?.scrollIntoView({block:'start'});formRef.current?.querySelector('input')?.focus()
  }
  function refresh(){setError('');setDeleteTarget(null);setAttempt(a=>a+1)}
  async function submit(event){
    event.preventDefault()
    if(busy||!rows)return
    let entry
    setError('');setSuccess('')
    try{entry=parseEntry(form)}catch(e){setError(e.message);return}
    setBusy(true);setDeleteTarget(null)
    try{
      if(original) await updateDailyEntry(original,entry)
      else await createDailyEntry(entry)
      setSuccess(original?'Measurement updated.':'Measurement saved.')
      resetForm();setAttempt(a=>a+1)
    }catch(e){setError(mutationError(e))}
    finally{setBusy(false)}
  }
  async function remove(){
    if(!deleteTarget||busy||!rows)return
    setBusy(true);setError('');setSuccess('')
    try{
      await deleteDailyEntry(deleteTarget)
      if(original===deleteTarget)resetForm()
      setDeleteTarget(null);setSuccess('Measurement deleted.');setAttempt(a=>a+1)
    }catch(e){setError(mutationError(e));setDeleteTarget(null)}
    finally{setBusy(false)}
  }
  const field=(key,label,settings)=><label className="sm2-log-field">{label}<input required value={form[key]} onChange={event=>setForm(f=>({...f,[key]:event.target.value}))} {...settings}/></label>
  return <div className="sm2-log">
    <header className="sm2-log-header"><div><h1>Daily Log</h1><p>Record one day's activity, sleep and self-reported stress.</p></div><a className="sm2-log-overview" href={pageHref('overview')}>View Personal Overview</a></header>
    <p className="sm2-log-notice"><strong>Local storage</strong> · Measurements stay in your local database. Sample history and study participant data are separate.</p>
    <div className="sm2-log-layout">
      <section className="sm2-card sm2-log-entry" ref={formRef}>
        <h2>{original?'Edit measurement':'Add measurement'}</h2>
        <p>All three measurements are required. Choose today or a past date.</p>
        <form onSubmit={submit}>
          <fieldset disabled={busy||!rows}>
            {field('date','Date',{type:'date',min:MIN_LOG_DATE,max:localToday()})}
            {field('daily_steps','Daily steps',{type:'number',min:0,max:MAX_LOG_STEPS,step:1,placeholder:'e.g. 6500'})}
            {field('sleep_score','Sleep score (0–100)',{type:'number',min:0,max:100,step:'any',placeholder:'e.g. 75'})}
            {field('stress_score','Stress score (0–100)',{type:'number',min:0,max:100,step:'any',placeholder:'e.g. 30'})}
            <div className="sm2-log-actions">
              <button type="submit" className="sm2-log-primary">{busy?'Working…':original?'Save changes':'Save measurement'}</button>
              {original&&<button type="button" className="sm2-log-secondary" onClick={()=>{resetForm();setSuccess('')}}>Cancel edit</button>}
            </div>
          </fieldset>
        </form>
        {success&&<p className="sm2-log-success" role="status">{success}</p>}
        {error&&<p className="sm2-log-error" role="alert">{error}</p>}
      </section>
      <section className="sm2-card sm2-log-history">
        <div className="sm2-log-history-head"><div><h2>Recorded days {rows&&<span>({rows.length})</span>}</h2><p>Latest first. Edit or remove an existing date.</p></div><button className="sm2-log-secondary" onClick={refresh} disabled={busy}>Reload</button></div>
        {!active&&<p role="status">Loading daily log…</p>}
        {active?.error&&<p role="alert" className="sm2-log-error">Daily log unavailable. Check the local API and reload.</p>}
        {rows?.length===0&&<div className="sm2-log-empty"><h3>No daily records yet</h3><p>Save your first measurement to build your personal history.</p></div>}
        {rows?.length>0&&<div className="sm2-log-table-scroll"><table><thead><tr><th>Date</th><th>Steps</th><th>Sleep</th><th>Stress</th><th>Actions</th></tr></thead><tbody>
          {[...rows].reverse().map(row=><tr key={row.date}>
          <td>{dateLabel(row.date,true)}</td><td>{metricNumber(row.daily_steps)}</td><td>{metricNumber(row.sleep_score,1)}</td><td>{metricNumber(row.stress_score,1)}</td>
          <td><div className="sm2-log-row-actions"><button disabled={busy} className="sm2-log-edit" onClick={()=>edit(row)} aria-label={`Edit ${row.date}`}>Edit</button><button disabled={busy} className="sm2-log-delete" onClick={()=>{setDeleteTarget(row.date);setError('');setSuccess('')}} aria-label={`Delete ${row.date}`}>Delete</button></div></td>
          </tr>)}
        </tbody></table></div>}
        {deleteTarget&&<section className="sm2-log-confirm" aria-label="Confirm deletion"><h3>Delete {dateLabel(deleteTarget,true)}?</h3><p>This permanently removes the measurement from your daily log.</p><div className="sm2-log-actions"><button type="button" className="sm2-log-danger" disabled={busy} onClick={remove}>Confirm delete</button><button type="button" className="sm2-log-secondary" disabled={busy} onClick={()=>setDeleteTarget(null)}>Cancel</button></div></section>}
        <p className="sm2-log-history-note">Scores use a 0–100 scale. In Personal Overview, select “My daily log” to see your recorded trends.</p>
      </section>
    </div>
  </div>
}
