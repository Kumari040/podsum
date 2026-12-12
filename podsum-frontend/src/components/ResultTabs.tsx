import { useState } from 'react'
import { BookOpen, Captions, Layers3, Sparkles } from 'lucide-react'
import type { ReactNode } from 'react'

export type ResultTab = 'overview' | 'transcript' | 'chapters' | 'summary'
const tabs: { id: ResultTab; label: string; icon: typeof BookOpen }[] = [
  { id: 'overview', label: 'Overview', icon: Sparkles },
  { id: 'transcript', label: 'Transcript', icon: Captions },
  { id: 'chapters', label: 'Chapters', icon: Layers3 },
  { id: 'summary', label: 'Summary', icon: BookOpen },
]
export default function ResultTabs({ children }: { children: (tab: ResultTab) => ReactNode }) {
  const [tab, setTab] = useState<ResultTab>('overview')
  return (
    <section>
      <div className="mb-7 flex gap-1 overflow-x-auto border-b border-line">
        {tabs.map(({ id, label, icon: Icon }) => (
          <button key={id} onClick={() => setTab(id)} className={`tab-button ${tab === id ? 'tab-active' : ''}`}>
            <Icon size={16}/>{label}
          </button>
        ))}
      </div>
      {children(tab)}
    </section>
  )
}
