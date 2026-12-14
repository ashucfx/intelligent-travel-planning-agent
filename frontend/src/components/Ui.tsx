import type { ReactNode } from 'react'
import { AlertCircle, Check, Circle, LoaderCircle } from 'lucide-react'

export function PageHeading({ eyebrow, title, detail }: { eyebrow: string; title: string; detail?: string }) {
  return <div className="page-heading"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1>{detail && <p>{detail}</p>}</div>
}

export function Alert({ children, tone = 'error' }: { children: ReactNode; tone?: 'error' | 'warning' | 'success' }) {
  const Icon = tone === 'success' ? Check : AlertCircle
  return <div className={`alert alert-${tone}`} role={tone === 'error' ? 'alert' : 'status'}><Icon size={18} /><span>{children}</span></div>
}

export function LoadingState({ label = 'Loading trip details' }: { label?: string }) {
  return <div className="loading-state" role="status"><LoaderCircle className="spin" size={24} /><span>{label}</span></div>
}

export const stages = [
  { id: 'queued', label: 'Request received' },
  { id: 'running', label: 'Research and itinerary' },
  { id: 'awaiting_approval', label: 'Ready for review' },
  { id: 'approved', label: 'Approved' },
] as const

export function StatusTimeline({ status }: { status: string }) {
  const current = stages.findIndex((stage) => stage.id === status)
  return <ol className="status-timeline" aria-label="Trip workflow status">
    {stages.map((stage, index) => {
      const complete = current >= 0 && index < current
      const active = stage.id === status || (status === 'running' && stage.id === 'running')
      const Icon = complete ? Check : active && status === 'running' ? LoaderCircle : Circle
      return <li key={stage.id} className={`${complete ? 'is-complete' : ''} ${active ? 'is-active' : ''}`}>
        <span className="timeline-icon"><Icon size={15} className={active && status === 'running' ? 'spin' : ''} /></span>
        <span>{stage.label}</span>
      </li>
    })}
  </ol>
}
