import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, CheckCircle2, CircleAlert, LoaderCircle } from 'lucide-react'
import Navbar from '../components/Navbar'
import ProcessingSteps from '../components/ProcessingSteps'
import { getJobStatus } from '../services/api'
import type { JobStatusResponse } from '../types'

export default function Processing() {
  const { jobId='' } = useParams()
  const navigate = useNavigate()
  const [job,setJob] = useState<JobStatusResponse|null>(null)
  const [error,setError] = useState('')
  const [retry,setRetry] = useState(0)

  useEffect(()=>{
    let active = true
    let timer: ReturnType<typeof setTimeout>
    const poll = async () => {
      try {
        const data = await getJobStatus(jobId)
        if (!active) return
        setJob(data); setError('')
        if (data.status === 'completed') { navigate(`/results/${jobId}`,{replace:true}); return }
        if (data.status !== 'failed') timer = setTimeout(poll,2500)
      } catch (e:any) {
        if (!active) return
        setError(e?.response?.data?.detail || e?.message || 'Unable to retrieve job status.')
        timer = setTimeout(poll,5000)
      }
    }
    if (jobId) poll()
    return ()=>{active=false;clearTimeout(timer)}
  },[jobId,navigate,retry])

  const failed = job?.status === 'failed'
  const progress = Math.max(0,Math.min(100,job?.progress ?? 0))
  return <div className="min-h-screen"><Navbar/><main className="container-narrow py-12 md:py-16">
    <Link to="/workspace" className="mb-8 inline-flex items-center gap-2 text-sm text-muted hover:text-white"><ArrowLeft size={15}/> Back to workspace</Link>
    <div className="surface-card mx-auto max-w-2xl p-6 md:p-10">
      <div className="text-center">
        <div className={`mx-auto flex h-16 w-16 items-center justify-center rounded-2xl ${failed?'bg-red-500/10 text-red-300':'bg-accent/10 text-accent'}`}>{failed?<CircleAlert size={28}/>:job?.status==='completed'?<CheckCircle2 size={28}/>:<LoaderCircle size={28} className="animate-spin"/>}</div>
        <p className="eyebrow mt-6">JOB {jobId.slice(0,10).toUpperCase()}</p>
        <h1 className="mt-3 font-display text-3xl font-semibold">{failed?'Something went wrong':'Making sense of your media'}</h1>
        <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-muted">{failed?job?.error || 'The processing job could not be completed.':job?.message || 'Your media is moving through the Podsum pipeline. This page updates automatically.'}</p>
      </div>
      <div className="mt-9 rounded-xl border border-line bg-ink/70 p-5">
        <div className="mb-3 flex items-center justify-between text-xs"><span className="font-semibold text-white">Overall progress</span><span className="font-mono text-accent">{progress}%</span></div>
        <div className="h-2 overflow-hidden rounded-full bg-white/[.07]"><div className="h-full rounded-full bg-accent transition-all duration-700" style={{width:`${progress}%`}}/></div>
      </div>
      <div className="mt-9"><h2 className="mb-6 text-sm font-semibold">Processing stages</h2><ProcessingSteps current={job?.current_stage} failed={!!failed}/></div>
      {error&&<div className="mt-7 rounded-xl border border-amber-500/25 bg-amber-500/10 p-4 text-sm text-amber-200">{error}</div>}
      {failed&&<button onClick={()=>{setJob(null);setError('');setRetry(x=>x+1)}} className="btn-secondary mt-8 w-full">Retry status check</button>}
      <p className="mt-8 text-center text-[11px] text-muted">You can keep this tab open. We'll take you to your results when processing is complete.</p>
    </div>
  </main></div>
}
