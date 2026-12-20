import {useEffect,useRef,useState} from 'react'
import {formatCategory,getCoachSuggestions} from '../../services/wellnessCoachApi.js'
import './WellnessCoach.css'

const PILLARS = [
  {key:'move',label:'Move',subtitle:'Gentle movement'},
  {key:'reset',label:'Reset',subtitle:'Rest and relaxation'},
  {key:'nourish',label:'Nourish',subtitle:'Everyday nourishment and habits'},
]

export default function WellnessCoach() {
  const [description,setDescription]=useState('')
  const [result,setResult]=useState(null)
  const [error,setError]=useState('')
  const [loading,setLoading]=useState(false)
  const controller=useRef(null)
  useEffect(()=>()=>controller.current?.abort(),[])
  async function submit(event) {
    event.preventDefault()
    if(loading)return
    setResult(null);setError('')
    if(!description.trim()){setError('Please describe how you are feeling.');return}
    const request=new AbortController()
    controller.current=request
    setLoading(true)
    try{
      const data=await getCoachSuggestions(description,{signal:request.signal})
      if(!request.signal.aborted){
        if(data.status==='needs_clarification')setError(data.message)
        else setResult(data)
      }
    }catch{
      if(!request.signal.aborted)setError('Suggestions could not be loaded. Check the Wellness Coach connection and try again.')
    }finally{
      if(!request.signal.aborted)setLoading(false)
    }
  }
  return <section className="sm1-wellness-coach">
    <header className="sm1-header"><h1>Wellness Coach</h1><p>Describe how you feel to explore simple everyday wellness activities.</p></header>
    <section className="sm2-card sm1-checkin">
      <h2>How are you feeling today?</h2>
      <p>Use your own words. This check-in is separate from your daily log.</p>
      <form onSubmit={submit}>
        <label htmlFor="sm1-description">Describe your experience</label>
        <textarea id="sm1-description" value={description} disabled={loading} onChange={event=>{setDescription(event.target.value);setResult(null);setError('')}} rows={5} placeholder="For example: My shoulders feel tense after a long day at my desk."/>
        <button type="submit" className="sm1-primary" disabled={loading}>{loading?'Finding suggestions…':'Get suggestions'}</button>
      </form>
      {error&&<p className="sm1-message" role="alert">{error}</p>}
      {loading&&<p role="status">Finding wellness suggestions…</p>}
    </section>
    {result&&<div className="sm1-result" aria-live="polite">
      <section className="sm2-card sm1-match">
        <h2>Suggestions for {formatCategory(result.category).toLowerCase()}</h2>
        <p>These activities are matched to your description, not a medical assessment.</p>
      </section>
      <div className="sm1-pillar-grid">
        {PILLARS.map(p=><article key={p.key} className="sm2-card sm1-pillar">
          <h2>{p.label}</h2><p>{p.subtitle}</p>
          <ul>{result.recommendations[p.key].map((item,i)=><li key={i}>{item}</li>)}</ul>
        </article>)}
      </div>
      <details className="sm2-card sm2-technical"><summary>View technical details</summary>
        <p>Predicted wellness category: {formatCategory(result.category)}. Model confidence: {(result.confidence*100).toFixed(2)}%. This score is not a clinical probability.</p>
        <p>{result.message}</p><p>The classifier identifies a category; the existing recommendation rules provide suggestions for Move, Reset and Nourish.</p>
      </details>
    </div>}
    <p className="sm1-note">For general wellness exploration only. Not a diagnosis, treatment or substitute for professional care.</p>
  </section>
}
