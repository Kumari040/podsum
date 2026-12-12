import { Route, Routes } from 'react-router-dom'
import Home from './pages/Home'
import Workspace from './pages/Workspace'
import Processing from './pages/Processing'
import Results from './pages/Results'

export default function App() {
  return <Routes>
    <Route path="/" element={<Home/>}/>
    <Route path="/workspace" element={<Workspace/>}/>
    <Route path="/processing/:jobId" element={<Processing/>}/>
    <Route path="/results/:jobId" element={<Results/>}/>
    <Route path="*" element={<Home/>}/>
  </Routes>
}
