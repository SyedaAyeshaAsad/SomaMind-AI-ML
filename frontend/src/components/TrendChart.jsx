import { useId } from 'react'
import { dayNumber, dateLabel, metricNumber, splitSeries, yMaximum } from '../overview.js'

export default function TrendChart({ metric, observations, period }) {
  const id = useId()
  const series = splitSeries(observations, metric.key)
  const maxY = yMaximum(observations, metric.key)
  const left=43, right=311, top=13, bottom=126
  const firstDay=dayNumber(period.start), span=dayNumber(period.end)-firstDay
  const x = day => span === 0 ? (left+right)/2 : left+(day-firstDay)/span*(right-left)
  const y = value => bottom-value/maxY*(bottom-top)
  const ticks = [0,maxY/2,maxY]
  return <section className="sm2-card sm2-chart-card">
    <h3>{metric.label}</h3>
    <svg viewBox="0 0 324 158" role="img" aria-labelledby={id} className="sm2-chart-svg">
      <title id={id}>{metric.label} on recorded dates from {dateLabel(period.start)} to {dateLabel(period.end)}. Gaps are missing days.</title>
      {ticks.map(v => <g key={v}><line x1={left} x2={right} y1={y(v)} y2={y(v)} stroke="#e1e9e5"/><text x={left-6} y={y(v)+4} textAnchor="end" className="sm2-chart-label">{metricNumber(v,0)}</text></g>)}
      {series.map(segment => <g key={segment[0].date}>
        <polyline points={segment.map(p=>`${x(p.day)},${y(p.value)}`).join(' ')} fill="none" stroke={metric.color} strokeWidth="2.3" strokeLinejoin="round" strokeLinecap="round"/>
        {segment.map(p=><circle key={p.date} cx={x(p.day)} cy={y(p.value)} r={span>30?2.1:3.1} fill={metric.color}><title>{dateLabel(p.date,true)}: {metricNumber(p.value,metric.digits)} {metric.unit}</title></circle>)}
      </g>)}
      <text x={left} y="149" className="sm2-chart-label" textAnchor="start">{dateLabel(period.start)}</text>
      {span>0 && <text x={right} y="149" className="sm2-chart-label" textAnchor="end">{dateLabel(period.end)}</text>}
    </svg>
  </section>
}
