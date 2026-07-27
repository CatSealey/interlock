import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import Layout from './components/Layout'
import Home from './pages/Home'
import RBAC from './pages/RBAC'
import RLS from './pages/RLS'
import SoD from './pages/SoD'
import HealthChecks from './pages/HealthChecks'
import UserManagement from './pages/UserManagement'
import AuthNetwork from './pages/AuthNetwork'
import Monitoring from './pages/Monitoring'
import Integrations from './pages/Integrations'
import DataGovernance from './pages/DataGovernance'
import Migration from './pages/Migration'
import Templates from './pages/Templates'
import KnowledgeBase from './pages/KnowledgeBase'
import Settings from './pages/Settings'

export default function App() {
  return (
    <Router>
      <Toaster position="top-right" />
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/rbac" element={<RBAC />} />
          <Route path="/rls" element={<RLS />} />
          <Route path="/sod" element={<SoD />} />
          <Route path="/health-checks" element={<HealthChecks />} />
          <Route path="/user-management" element={<UserManagement />} />
          <Route path="/auth-network" element={<AuthNetwork />} />
          <Route path="/monitoring" element={<Monitoring />} />
          <Route path="/integrations" element={<Integrations />} />
          <Route path="/data-governance" element={<DataGovernance />} />
          <Route path="/migration" element={<Migration />} />
          <Route path="/templates" element={<Templates />} />
          <Route path="/knowledge-base" element={<KnowledgeBase />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </Layout>
    </Router>
  )
}
