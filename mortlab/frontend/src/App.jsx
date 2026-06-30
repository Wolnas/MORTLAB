import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Login from './pages/Login'
import Register from './pages/Register'
import Home from './pages/Home'
import Global from './pages/Global'
import CampoDashboard from './pages/CampoDashboard'
import CampoProyectos from './pages/CampoProyectos'
import ProyectoDetalle from './pages/ProyectoDetalle'
import CampoForo from './pages/CampoForo'
import ForoDiscusion from './pages/ForoDiscusion'
import CampoEventos from './pages/CampoEventos'
import CampoPapers from './pages/CampoPapers'
import PaperNuevo from './pages/PaperNuevo'
import PaperDetalle from './pages/PaperDetalle'
import CampoFuentes from './pages/CampoFuentes'
import Perfil from './pages/Perfil'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/" element={<Home />} />
        <Route path="/global" element={<Global />} />
        <Route path="/perfil/:id_investigador" element={<Perfil />} />

        {/* Dashboard del campo (reutilizable: Biología, Informática, …) */}
        <Route path="/campo/:id_rama" element={<CampoDashboard />} />
        <Route path="/campo/:id_rama/proyectos" element={<CampoProyectos />} />
        <Route path="/campo/:id_rama/proyectos/:id_metodo" element={<ProyectoDetalle />} />
        <Route path="/campo/:id_rama/foro" element={<CampoForo />} />
        <Route path="/campo/:id_rama/foro/:id_metodo" element={<ForoDiscusion />} />
        <Route path="/campo/:id_rama/eventos" element={<CampoEventos />} />
        <Route path="/campo/:id_rama/papers" element={<CampoPapers />} />
        <Route path="/campo/:id_rama/papers/nuevo" element={<PaperNuevo />} />
        <Route path="/campo/:id_rama/papers/:id_paper" element={<PaperDetalle />} />
        <Route path="/campo/:id_rama/fuentes" element={<CampoFuentes />} />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
