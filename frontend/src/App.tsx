import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Home from './pages/Home'
import RBAC from './pages/RBAC'

export default function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/rbac" element={<RBAC />} />
        </Routes>
      </Layout>
    </Router>
  )
}
