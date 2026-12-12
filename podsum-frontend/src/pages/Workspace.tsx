import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, ArrowRight, Check, FileAudio, FileVideo, Link2, LoaderCircle, Music2, UploadCloud, X } from 'lucide-react'
import Navbar from '../components/Navbar'
import { createUploadJob, createYoutubeJob } from '../services/api'
import type { ChapterMethod } from '../types'

const methods: { id: ChapterMethod; name: string; description: string }[] = [
  { id: 'semantic', name: 'Semantic', description: 'Detect topic shifts using sentence meaning.' },
  { id: 'llm', name: 'LLM', description: 'Ask a language model to identify chapter boundaries.' },
  { id: 'both', name: 'Both methods', description: 'Run both approaches and compare the results.' },
]
const validTypes = ['audio/mpeg','audio/wav','audio/x-wav','audio/mp4','audio/aac','audio/ogg','audio/flac','video/mp4','video/quicktime','video/webm','video/x-matroska']
function formatBytes(bytes: number) { return bytes < 1024*1024 ? `${(bytes/1024).toFixed(0)} KB` : `${(bytes/1024/1024).toFixed(1)} MB` }

export default function Workspace() {
  const [file,setFile] = useState<File|null>(null)
  const [url,setUrl] = useState('')
  const [method,setMethod] = useState<ChapterMethod>('both')
  const [source,setSource] = useState<'file'|'youtube'>('file')
  const [drag,setDrag] = useState(false)
  const [error,setError] = useState('')
  const [loading,setLoading] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)
  const navigate = useNavigate()

  function chooseFile(next: File|undefined) {
    setError('')
    if (!next) return
    const supported = validTypes.includes(next.type) || /\.(mp3|wav|m4a|aac|ogg|flac|mp4|mov|webm|mkv)$/i.test(next.name)
    if (!supported) { setError('Unsupported file type. Choose an MP3, WAV, M4A, MP4, MOV, WEBM or similar audio/video file.'); return }
    if (next.size > 500*1024*1024) { setError('File is larger than 500 MB. Choose a smaller file.'); return }
    setFile(next)
  }

  async function submit() {
    setError('')
    if (source === 'file' && !file) { setError('Choose an audio or video file first.'); return }
    if (source === 'youtube' && !/^https?:\/\/(www\.)?(youtube\.com|youtu\.be)\//i.test(url.trim())) { setError('Enter a valid YouTube URL.'); return }
    setLoading(true)
    try {
      const response = source === 'file' ? await createUploadJob(file!,method) : await createYoutubeJob(url.trim(),method)
      if (!response?.job_id) throw new Error('The API did not return a job_id.')
      navigate(`/processing/${response.job_id}`)
    } catch (e: any) {
      setError(e?.response?.data?.detail || e?.message || 'Could not start the job. Check that the backend is running.')
    } finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen"><Navbar/><main className="container-narrow py-12 md:py-16">
      <a href="/" className="mb-8 inline-flex items-center gap-2 text-sm text-muted transition hover:text-white"><ArrowLeft size={15}/> Back home</a>
      <div className="mb-10"><p className="eyebrow">YOUR WORKSPACE</p><h1 className="mt-4 font-display text-4xl font-semibold tracking-tight md:text-5xl">What are we <span className="text-accent">summarizing?</span></h1><p className="mt-4 text-muted">Add a recording or a YouTube link to get started.</p></div>
      <div className="surface-card p-5 md:p-8">
        <div className="mb-7 flex rounded-xl border border-line bg-ink p-1">
          <button onClick={()=>{setSource('file');setError('')}} className={`source-tab ${source==='file'?'source-active':''}`}><UploadCloud size={16}/> Upload a file</button>
          <button onClick={()=>{setSource('youtube');setError('')}} className={`source-tab ${source==='youtube'?'source-active':''}`}><Link2 size={16}/> YouTube URL</button>
        </div>
        {source==='file' ? <div onDragOver={e=>{e.preventDefault();setDrag(true)}} onDragLeave={()=>setDrag(false)} onDrop={e=>{e.preventDefault();setDrag(false);chooseFile(e.dataTransfer.files[0])}} onClick={()=>!file&&inputRef.current?.click()} className={`upload-zone ${drag?'upload-zone-drag':''} ${file?'upload-zone-file':''}`}>
          <input ref={inputRef} type="file" accept="audio/*,video/*,.mkv,.flac" className="hidden" onChange={e=>chooseFile(e.target.files?.[0])}/>
          {file ? <><div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-accent/10 text-accent">{file.type.startsWith('video')?<FileVideo size={25}/>:<FileAudio size={25}/>}</div><div className="min-w-0 flex-1 text-left"><p className="truncate font-semibold text-white">{file.name}</p><p className="mt-1 text-sm text-muted">{formatBytes(file.size)} · Ready to upload</p></div><button type="button" onClick={e=>{e.stopPropagation();setFile(null)}} className="icon-button"><X size={17}/></button></> :
          <><div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-accent/20 bg-accent/10 text-accent"><UploadCloud size={25}/></div><p className="mt-5 font-semibold">Drop your audio or video here</p><p className="mt-2 text-sm text-muted">or <span className="text-accent">browse files</span> from your device</p><p className="mt-5 text-[11px] tracking-wide text-muted">MP3 · WAV · M4A · MP4 · MOV · WEBM · MAX 500 MB</p></>}
        </div> : <div className="rounded-2xl border border-line bg-ink/70 p-5 md:p-7"><label className="mb-3 block text-sm font-semibold">YouTube video URL</label><div className="flex items-center gap-3 rounded-xl border border-line bg-panel px-4"><Link2 size={18} className="shrink-0 text-muted"/><input value={url} onChange={e=>setUrl(e.target.value)} placeholder="https://www.youtube.com/watch?v=..." className="h-14 min-w-0 flex-1 bg-transparent text-sm outline-none placeholder:text-muted/60"/></div><p className="mt-3 text-xs text-muted">Paste a public YouTube video link to summarize its content.</p></div>}
        <div className="mt-9"><div className="flex items-center justify-between"><h2 className="font-display text-lg font-semibold">Chapter generation</h2><span className="rounded-full border border-line px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wider text-muted">Choose one</span></div><p className="mt-2 text-sm text-muted">How should Podsum find topic boundaries?</p>
          <div className="mt-4 grid gap-3 md:grid-cols-3">{methods.map(m=><button key={m.id} onClick={()=>setMethod(m.id)} className={`method-card ${method===m.id?'method-selected':''}`}><div className="flex items-center justify-between"><span className="font-semibold">{m.name}</span><span className={`flex h-5 w-5 items-center justify-center rounded-full border ${method===m.id?'border-accent bg-accent text-ink':'border-line'}`}>{method===m.id&&<Check size={12}/>}</span></div><p className="mt-2 text-left text-xs leading-5 text-muted">{m.description}</p></button>)}</div>
        </div>
        {error&&<div className="mt-6 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">{error}</div>}
        <div className="mt-8 flex flex-col-reverse items-center justify-between gap-4 border-t border-line pt-6 sm:flex-row"><p className="flex items-center gap-2 text-xs text-muted"><Music2 size={14}/> Your media is processed by your connected backend.</p><button onClick={submit} disabled={loading} className="btn-primary w-full sm:w-auto">{loading?<><LoaderCircle size={16} className="animate-spin"/> Starting job...</>:<>Start summarizing <ArrowRight size={16}/></>}</button></div>
      </div>
    </main></div>
  )
}
