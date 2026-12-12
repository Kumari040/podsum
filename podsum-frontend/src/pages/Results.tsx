import { useEffect, useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ArrowLeft, Check, Clock3, Copy, Download, FileText, Layers3, LoaderCircle, Search, Sparkles } from 'lucide-react'
import Navbar from '../components/Navbar'
import ResultTabs from '../components/ResultTabs'
import { downloadJobResult, getJobResult } from '../services/api'
import type { Chapter, JobResult, TranscriptSegment } from '../types'

function stamp(seconds:number) {
  const s=Math.max(0,Math.floor(seconds||0)), h=Math.floor(s/3600), m=Math.floor((s%3600)/60), sec=s%60
  return h>0 ? `${h}:${String(m).padStart(2,'0')}:${String(sec).padStart(2,'0')}` : `${m}:${String(sec).padStart(2,'0')}`
}
function CopyButton({text}:{text:string}) {
  const [copied,setCopied]=useState(false)
  return <button className="small-action" onClick={async()=>{await navigator.clipboard.writeText(text);setCopied(true);setTimeout(()=>setCopied(false),1500)}}>{copied?<Check size={14}/>:<Copy size={14}/>} {copied?'Copied':'Copy'}</button>
}
export default function Results() {
  const {jobId=''}=useParams()
  const [result,setResult]=useState<JobResult|null>(null)
  const [error,setError]=useState('')
  const [loading,setLoading]=useState(true)
  const [search,setSearch]=useState('')
  const [downloading,setDownloading]=useState(false)
  useEffect(()=>{getJobResult(jobId).then(setResult).catch((e:any)=>setError(e?.response?.data?.detail||e?.message||'Could not load results.')).finally(()=>setLoading(false))},[jobId])
  const transcript=result?.transcript||[]
  const chapters=result?.chapters||[]
  const filtered=useMemo(()=>transcript.filter(s=>s.text.toLowerCase().includes(search.toLowerCase())),[transcript,search])
  const transcriptText=transcript.map(s=>`[${stamp(s.start)}] ${s.text}`).join('\n')
  const chapterText=chapters.map(c=>`${stamp(c.start)} ${c.title}\n${c.summary}`).join('\n\n')
  async function handleDownload(){setDownloading(true);try{await downloadJobResult(jobId)}catch(e:any){setError(e?.message||'Download failed.')}finally{setDownloading(false)}}
  if(loading)return <div className="min-h-screen"><Navbar/><div className="container-narrow py-32 text-center"><LoaderCircle className="mx-auto animate-spin text-accent" size={30}/><p className="mt-4 text-sm text-muted">Loading your results...</p></div></div>
  if(error||!result)return <div className="min-h-screen"><Navbar/><div className="container-narrow py-24"><div className="surface-card p-8 text-center"><p className="text-red-300">{error||'No result found.'}</p><Link to="/workspace" className="btn-primary mt-6">Back to workspace</Link></div></div></div>
  return <div className="min-h-screen"><Navbar/><main className="container-wide py-10 md:py-14">
    <div className="flex flex-wrap items-center justify-between gap-4"><Link to="/workspace" className="inline-flex items-center gap-2 text-sm text-muted hover:text-white"><ArrowLeft size={15}/> New summary</Link><button onClick={handleDownload} disabled={downloading} className="btn-secondary">{downloading?<LoaderCircle size={15} className="animate-spin"/>:<Download size={15}/>} Download results</button></div>
    <div className="mt-9 max-w-3xl"><p className="eyebrow">YOUR SUMMARY IS READY</p><h1 className="mt-4 break-words font-display text-4xl font-semibold tracking-tight md:text-5xl">{result.title||'Untitled recording'}</h1><div className="mt-5 flex flex-wrap gap-4 text-xs text-muted"><span className="flex items-center gap-1.5"><Clock3 size={14}/>{result.duration?stamp(result.duration):'Duration unavailable'}</span><span className="flex items-center gap-1.5"><Layers3 size={14}/>{chapters.length} chapters</span><span className="rounded-full border border-line px-2 py-1 uppercase tracking-wider">{result.method||'Summary'}</span></div></div>
    <div className="mt-9 grid gap-4 sm:grid-cols-3"><div className="stat-card"><p className="stat-label">CHAPTERS</p><p className="stat-number">{chapters.length}</p></div><div className="stat-card"><p className="stat-label">TRANSCRIPT SEGMENTS</p><p className="stat-number">{transcript.length}</p></div><div className="stat-card"><p className="stat-label">SOURCE</p><p className="mt-3 text-lg font-semibold capitalize">{result.source||'Media upload'}</p></div></div>
    <div className="mt-12"><ResultTabs>{tab=>{
      if(tab==='overview')return <div className="grid gap-6 lg:grid-cols-[1.2fr_.8fr]"><section className="surface-card p-6 md:p-8"><div className="flex items-center gap-2 text-sm font-semibold"><Sparkles size={17} className="text-accent"/> TL;DR</div><p className="mt-5 text-[15px] leading-8 text-white/80">{result.tldr||'No TL;DR was returned by the backend.'}</p><div className="mt-7 border-t border-line pt-5"><div className="flex items-center justify-between"><h3 className="font-semibold">Overview</h3><CopyButton text={result.overview||result.tldr||''}/></div><p className="mt-3 whitespace-pre-line text-sm leading-7 text-muted">{result.overview||'No overview available.'}</p></div></section><section className="surface-card p-6"><div className="flex items-center gap-2 font-semibold"><Layers3 size={17} className="text-accent"/> Chapter guide</div><div className="mt-5 space-y-4">{chapters.slice(0,6).map((c,i)=><div key={i} className="flex gap-3"><span className="font-mono text-xs text-accent">{stamp(c.start)}</span><p className="text-sm">{c.title}</p></div>)}</div></section></div>
      if(tab==='transcript')return <section className="surface-card p-5 md:p-7"><div className="mb-6 flex flex-wrap items-center justify-between gap-3"><div><h2 className="font-display text-xl font-semibold">Full transcript</h2><p className="mt-1 text-xs text-muted">{transcript.length} timestamped segments</p></div><div className="flex gap-2"><label className="flex h-9 items-center gap-2 rounded-lg border border-line px-3"><Search size={14} className="text-muted"/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search transcript" className="w-36 bg-transparent text-xs outline-none placeholder:text-muted/60"/></label><CopyButton text={transcriptText}/></div></div><div className="divide-y divide-line">{filtered.map((s,i)=><div key={i} className="flex gap-4 py-4"><span className="w-14 shrink-0 pt-0.5 font-mono text-xs text-accent">{stamp(s.start)}</span><p className="text-sm leading-7 text-white/80">{s.text}</p></div>)}{filtered.length===0&&<p className="py-10 text-center text-sm text-muted">No matching transcript segments.</p>}</div></section>
      if(tab==='chapters')return <section><div className="mb-5 flex items-center justify-between"><div><h2 className="font-display text-xl font-semibold">Chapters</h2><p className="mt-1 text-xs text-muted">Jump through the key topics in this recording.</p></div><CopyButton text={chapterText}/></div><div className="grid gap-3 md:grid-cols-2">{chapters.map((c,i)=><ChapterCard key={i} chapter={c} index={i}/>)}</div>{chapters.length===0&&<Empty label="No chapters were returned by the backend."/>}</section>
      return <section className="surface-card p-5 md:p-8"><div className="mb-6 flex items-center justify-between"><div><h2 className="font-display text-xl font-semibold">Chapter summaries</h2><p className="mt-1 text-xs text-muted">A concise breakdown of every topic.</p></div><CopyButton text={chapterText}/></div><div className="space-y-7">{chapters.map((c,i)=><div key={i} className="border-b border-line pb-6 last:border-0 last:pb-0"><div className="flex flex-wrap items-center gap-3"><span className="rounded-md bg-accent/10 px-2 py-1 font-mono text-[11px] text-accent">{stamp(c.start)} – {stamp(c.end)}</span><h3 className="font-semibold">{c.title}</h3></div><p className="mt-3 text-sm leading-7 text-muted">{c.summary}</p></div>)}</div>{chapters.length===0&&<Empty label="No chapter summaries available."/>}</section>
    }}</ResultTabs></div>
  </main></div>
}
function ChapterCard({chapter,index}:{chapter:Chapter;index:number}) {
  return <article className="surface-card p-5"><div className="flex items-center justify-between"><span className="text-xs font-semibold tracking-wider text-accent">CHAPTER {String(index+1).padStart(2,'0')}</span><span className="font-mono text-[11px] text-muted">{stamp(chapter.start)} – {stamp(chapter.end)}</span></div><h3 className="mt-4 font-display text-lg font-semibold">{chapter.title}</h3><p className="mt-2 text-sm leading-6 text-muted">{chapter.summary}</p></article>
}
function Empty({label}:{label:string}) { return <div className="surface-card p-10 text-center text-sm text-muted"><FileText className="mx-auto mb-3" size={22}/>{label}</div> }
