import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Home as HomeIcon, Lock } from 'lucide-react'

interface LayoutProps {
  children: ReactNode
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation()

  const isActive = (path: string) => location.pathname === path

  return (
    <div className="flex h-screen bg-slate-100 dark:bg-slate-950">
      {/* Sidebar */}
      <aside className="w-64 bg-white dark:bg-slate-900 border-r border-slate-200 dark:border-slate-700 shadow-sm">
        <div className="p-6">
          <h1 className="text-2xl font-bold text-primary-600">InterLock</h1>
          <p className="text-sm text-slate-500 mt-1">Snowflake Security</p>
        </div>

        <nav className="mt-8 space-y-2 px-4">
          <Link
            to="/"
            className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/')
                ? 'bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400'
                : 'text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800'
            }`}
          >
            <HomeIcon size={20} />
            <span className="font-medium">Home</span>
          </Link>

          <Link
            to="/rbac"
            className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/rbac')
                ? 'bg-primary-50 dark:bg-primary-900/20 text-primary-600 dark:text-primary-400'
                : 'text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800'
            }`}
          >
            <Lock size={20} />
            <span className="font-medium">RBAC Orchestration</span>
          </Link>
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 w-64">
          <div className="text-xs text-slate-500 dark:text-slate-400">
            <p>API: http://localhost:8000</p>
            <p className="mt-1">Docs: /api/docs</p>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <div className="p-8">
          {children}
        </div>
      </main>
    </div>
  )
}
