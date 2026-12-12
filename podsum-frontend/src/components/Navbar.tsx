import { AudioWaveform, ArrowUpRight } from 'lucide-react'
import { Link, useLocation } from 'react-router-dom'

export default function Navbar() {
  const location = useLocation()
  return (
    <header className="nav-shell">
      <div className="container-wide flex h-[76px] items-center justify-between">
        <Link to="/" className="flex items-center gap-3">
          <span className="brand-mark"><AudioWaveform size={21} strokeWidth={2.4} /></span>
          <span className="font-display text-[21px] font-bold tracking-tight">podsum<span className="text-accent">.</span></span>
        </Link>
        <nav className="hidden items-center gap-8 text-sm text-muted md:flex">
          <a href="/#features" className="transition hover:text-white">Features</a>
          <a href="/#how-it-works" className="transition hover:text-white">How it works</a>
          <a href="https://github.com/Souraditya/Podcast-and-Video-Summarizer" target="_blank" rel="noreferrer" className="transition hover:text-white">GitHub <ArrowUpRight className="ml-1 inline" size={13}/></a>
        </nav>
        <Link to="/workspace" className={`btn-nav ${location.pathname === '/workspace' ? 'btn-nav-active' : ''}`}>
          Open workspace <ArrowUpRight size={15}/>
        </Link>
      </div>
    </header>
  )
}
