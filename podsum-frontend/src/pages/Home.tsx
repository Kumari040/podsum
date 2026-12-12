import { ArrowRight, AudioLines, Captions, Clock3, FileAudio2, Layers3, Link2, Sparkles, WandSparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import Navbar from '../components/Navbar'

const features = [
  { icon: Captions, title: 'Accurate transcripts', text: 'Follow every idea with timestamped speech-to-text.' },
  { icon: Layers3, title: 'Smart chapters', text: 'Automatically split long recordings into meaningful topics.' },
  { icon: Sparkles, title: 'Useful summaries', text: 'Get chapter notes and a concise TL;DR in one place.' },
]
export default function Home() {
  return (
    <div className="min-h-screen overflow-hidden">
      <Navbar/>
      <main>
        <section className="hero-grid relative">
          <div className="container-wide relative z-10 grid min-h-[650px] items-center gap-12 py-20 lg:grid-cols-[1.05fr_.95fr]">
            <div className="max-w-[660px]">
              <div className="eyebrow"><span className="eyebrow-dot"/> YOUR MEDIA, MADE MEANINGFUL</div>
              <h1 className="mt-7 font-display text-[clamp(3.4rem,7vw,6.5rem)] font-semibold leading-[.98] tracking-[-.065em]">
                Listen less.<br/><span className="text-accent">Understand</span><br/>more.
              </h1>
              <p className="mt-8 max-w-[490px] text-lg leading-8 text-muted">
                Turn long podcasts, lectures and videos into clear transcripts, smart chapters and summaries you can actually use.
              </p>
              <div className="mt-10 flex flex-wrap items-center gap-4">
                <Link to="/workspace" className="btn-primary">Get started <ArrowRight size={17}/></Link>
                <a href="#how-it-works" className="btn-secondary">See how it works</a>
              </div>
              <div className="mt-12 flex flex-wrap gap-x-7 gap-y-3 text-xs font-medium tracking-wide text-muted">
                <span className="flex items-center gap-2"><FileAudio2 size={15} className="text-accent"/> Audio & video files</span>
                <span className="flex items-center gap-2"><Link2 size={15} className="text-accent"/> YouTube links</span>
                <span className="flex items-center gap-2"><Clock3 size={15} className="text-accent"/> Timestamped notes</span>
              </div>
            </div>
            <div className="relative mx-auto w-full max-w-[520px]">
              <div className="hero-orb"/>
              <div className="floating-chip chip-one"><AudioLines size={16} className="text-accent"/> Audio detected</div>
              <div className="floating-chip chip-two"><Sparkles size={16} className="text-accent"/> 8 chapters found</div>
              <div className="preview-card relative">
                <div className="flex items-center justify-between border-b border-line px-6 py-5">
                  <div><p className="text-xs text-muted">YOUR WORKSPACE</p><p className="mt-1 font-display text-lg font-semibold">Episode breakdown</p></div>
                  <span className="rounded-full border border-accent/30 bg-accent/10 px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-accent">Ready</span>
                </div>
                <div className="p-6">
                  <div className="flex items-center gap-4 rounded-xl bg-white/[.035] p-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-accent text-ink"><AudioLines size={23}/></div>
                    <div className="min-w-0 flex-1"><p className="truncate font-semibold">The future of creativity</p><p className="mt-1 text-xs text-muted">Podcast episode · 42:18</p></div>
                    <span className="text-xs text-accent">100%</span>
                  </div>
                  <div className="mt-7 flex items-center justify-between"><p className="text-xs font-semibold uppercase tracking-wider text-muted">Generated chapters</p><span className="text-xs text-muted">8 topics</span></div>
                  <div className="mt-4 space-y-4">
                    {[['00:00','The big question',88],['06:42','Where ideas begin',64],['14:18','Building creative habits',78],['25:05','Tools and technology',52]].map(([time,title,width])=>(
                      <div key={String(time)} className="flex items-center gap-3"><span className="w-11 font-mono text-[10px] text-muted">{time}</span><div className="min-w-0 flex-1"><p className="mb-2 text-sm">{title}</p><div className="h-1.5 overflow-hidden rounded-full bg-white/[.07]"><div className="h-full rounded-full bg-accent/70" style={{width:`${width}%`}}/></div></div></div>
                    ))}
                  </div>
                  <div className="mt-7 rounded-xl border border-accent/15 bg-accent/[.055] p-4"><div className="flex items-center gap-2 text-xs font-semibold text-accent"><WandSparkles size={14}/> QUICK TAKEAWAY</div><p className="mt-2 text-sm leading-6 text-white/80">Creativity is a practice: build the conditions for ideas, then give them room to grow.</p></div>
                </div>
              </div>
            </div>
          </div>
        </section>
        <section id="features" className="container-wide py-24">
          <div className="max-w-xl"><p className="eyebrow">LESS SCRUBBING, MORE LEARNING</p><h2 className="section-title mt-5">Everything important.<br/><span className="text-muted">Nothing buried.</span></h2></div>
          <div className="mt-12 grid gap-4 md:grid-cols-3">
            {features.map(({icon:Icon,title,text},i)=><div className="feature-card" key={title}><div className="feature-icon"><Icon size={21}/></div><p className="mt-7 text-xs font-semibold tracking-widest text-muted">0{i+1}</p><h3 className="mt-2 font-display text-xl font-semibold">{title}</h3><p className="mt-3 text-sm leading-6 text-muted">{text}</p></div>)}
          </div>
        </section>
        <section id="how-it-works" className="border-y border-line bg-white/[.018] py-24">
          <div className="container-wide grid gap-12 lg:grid-cols-2 lg:items-center">
            <div><p className="eyebrow">A SIMPLE WORKFLOW</p><h2 className="section-title mt-5">From play button<br/>to <span className="text-accent">clear picture.</span></h2><p className="mt-6 max-w-md leading-7 text-muted">Drop in a recording or paste a YouTube link. Podsum handles the heavy lifting and brings the important parts to the surface.</p><Link to="/workspace" className="btn-primary mt-9">Try Podsum <ArrowRight size={16}/></Link></div>
            <div className="space-y-3">{[['01','Add your media','Upload an audio/video file or paste a YouTube URL.'],['02','Choose your method','Use semantic chaptering, LLM chaptering, or compare both.'],['03','Explore the results','Read, search, copy and download your generated notes.']].map(([n,t,d])=><div key={n} className="flex gap-5 rounded-2xl border border-line bg-panel/70 p-5"><span className="font-display text-2xl font-semibold text-accent">{n}</span><div><h3 className="font-semibold">{t}</h3><p className="mt-1 text-sm text-muted">{d}</p></div></div>)}</div>
          </div>
        </section>
      </main>
      <footer className="container-wide flex flex-wrap items-center justify-between gap-4 py-8 text-xs text-muted"><span>© {new Date().getFullYear()} Podsum. Built to make ideas easier to keep.</span><span>Powered by your PodSum AI pipeline</span></footer>
    </div>
  )
}
