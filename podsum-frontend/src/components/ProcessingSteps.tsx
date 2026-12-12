import { Check, Circle, LoaderCircle, AlertCircle } from 'lucide-react'
import type { ProcessingStage } from '../types'

const stages: { id: ProcessingStage; title: string; detail: string }[] = [
  { id: 'audio_extraction', title: 'Audio extraction', detail: 'Preparing a clean audio track' },
  { id: 'transcription', title: 'Transcription', detail: 'Converting speech into timestamped text' },
  { id: 'chapter_generation', title: 'Chapter generation', detail: 'Finding topic boundaries and titles' },
  { id: 'summarization', title: 'Summarization', detail: 'Writing chapter notes and the TL;DR' },
]

const order: ProcessingStage[] = ['queued', ...stages.map(s => s.id), 'completed']

export default function ProcessingSteps({ current, failed = false }: { current?: ProcessingStage; failed?: boolean }) {
  const currentIndex = Math.max(0, order.indexOf(current || 'queued'))
  return (
    <div className="space-y-0">
      {stages.map((stage, index) => {
        const done = current === 'completed' || currentIndex > index + 1
        const active = !failed && currentIndex === index + 1
        return (
          <div className="relative flex gap-4 pb-8 last:pb-0" key={stage.id}>
            {index !== stages.length - 1 && <div className={`absolute left-[15px] top-9 h-[calc(100%-12px)] w-px ${done ? 'bg-accent/60' : 'bg-line'}`} />}
            <div className={`relative z-10 flex h-8 w-8 shrink-0 items-center justify-center rounded-full border ${done ? 'border-accent bg-accent text-ink' : active ? 'border-accent/70 bg-accent/10 text-accent' : 'border-line bg-panel text-muted'}`}>
              {done ? <Check size={15}/> : active && !failed ? <LoaderCircle size={16} className="animate-spin"/> : failed && active ? <AlertCircle size={16}/> : <Circle size={9}/>}
            </div>
            <div className="pt-0.5">
              <p className={`font-semibold ${done || active ? 'text-white' : 'text-muted'}`}>{stage.title}</p>
              <p className="mt-1 text-sm text-muted">{stage.detail}</p>
            </div>
            {active && <span className="ml-auto pt-1 text-xs font-semibold uppercase tracking-wider text-accent">In progress</span>}
            {done && <span className="ml-auto pt-1 text-xs text-accent">Complete</span>}
          </div>
        )
      })}
    </div>
  )
}
