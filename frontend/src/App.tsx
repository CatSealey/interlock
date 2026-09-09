import { Suspense, lazy } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import Layout from './components/ui/Layout'

// Lazy load pages for better bundle size and performance
const Home = lazy(() => import('./pages/Home'))
const RBAC = lazy(() => import('./pages/RBAC'))
const FGAC = lazy(() => import('./pages/FGAC'))
const SoD = lazy(() => import('./pages/SoD'))
const HealthChecks = lazy(() => import('./pages/HealthChecks'))
const UserManagement = lazy(() => import('./pages/UserManagement'))
const AuthNetwork = lazy(() => import('./pages/AuthNetwork'))
const Monitoring = lazy(() => import('./pages/Monitoring'))
const Integrations = lazy(() => import('./pages/Integrations'))
const DataGovernance = lazy(() => import('./pages/DataGovernance'))
const Migration = lazy(() => import('./pages/Migration'))
const Templates = lazy(() => import('./pages/Templates'))
const KnowledgeBase = lazy(() => import('./pages/KnowledgeBase'))
const Settings = lazy(() => import('./pages/Settings'))

// Loading component for Suspense
const PageLoader = () => (
  <div className="flex items-center justify-center min-h-[400px]">
    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
  </div>
)

export default function App() {
  return (
    <Router>
      <Toaster position="top-right" />
      <Layout>
        <Suspense fallback={<PageLoader />}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/rbac" element={<RBAC />} />
            <Route path="/fgac" element={<FGAC />} />
            <Route path="/rls" element={<Navigate to="/fgac" replace />} />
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
        </Suspense>
      </Layout>
    </Router>
  )
}
