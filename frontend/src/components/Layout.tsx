import { ReactNode, useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import {
  Home as HomeIcon,
  Lock,
  Shield,
  Scale,
  Activity,
  Users,
  Globe,
  PieChart,
  Link2,
  Database,
  Rocket,
  FileText,
  BookOpen,
  Settings as SettingsIcon,
  Sun,
  Moon
} from 'lucide-react'
import { getLogoPath } from '../utils/themeDetector'
import { toggleTheme as toggleAppTheme, isDarkMode, onThemeChange } from '../utils/themeManager'

interface LayoutProps {
  children: ReactNode
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation()
  const [logoPath, setLogoPath] = useState(() => getLogoPath('large'))
  const [isDark, setIsDark] = useState(() => isDarkMode())

  useEffect(() => {
    // Listen for theme changes
    const unsubscribe = onThemeChange((dark) => {
      setIsDark(dark)
      setLogoPath(getLogoPath('large'))
    })

    return unsubscribe
  }, [])

  const handleToggleTheme = () => {
    const newIsDark = toggleAppTheme()
    setIsDark(newIsDark)
    setLogoPath(getLogoPath('large'))
  }

  const isActive = (path: string) => location.pathname === path

  const navItems = [
    { path: '/', label: 'Home', icon: HomeIcon },
    { path: '/rbac', label: 'RBAC Orchestration', icon: Lock },
    { path: '/rls', label: 'RLS & CLS Planner', icon: Shield },
    { path: '/sod', label: 'SoD Workspace', icon: Scale },
    { path: '/health-checks', label: 'Health Checks', icon: Activity },
    { path: '/user-management', label: 'User Management', icon: Users },
    { path: '/auth-network', label: 'Auth & Network', icon: Globe },
    { path: '/monitoring', label: 'Monitoring', icon: PieChart },
    { path: '/integrations', label: 'Integrations', icon: Link2 },
    { path: '/data-governance', label: 'Data Governance', icon: Database },
    { path: '/migration', label: 'Migration Studio', icon: Rocket },
    { path: '/templates', label: 'Gov Templates', icon: FileText },
    { path: '/knowledge-base', label: 'Knowledge Base', icon: BookOpen },
    { path: '/settings', label: 'Settings', icon: SettingsIcon },
  ]

  return (
    <div
      className="flex h-screen"
      style={{
        backgroundColor: `rgb(var(--color-bg-secondary))`,
        color: `rgb(var(--color-text-primary))`,
      }}
    >
      {/* Sidebar */}
      <aside
        className="w-64 border-r shadow-sm flex flex-col"
        style={{
          backgroundColor: `rgb(var(--color-bg-primary))`,
          borderColor: `rgb(var(--color-border-light))`,
        }}
      >
        <div className="p-6 flex items-center justify-center">
          <img src={logoPath} alt="InterLock" className="h-12 object-contain" />
        </div>

        <nav className="mt-4 space-y-1 px-4 flex-1 overflow-y-auto">
          {navItems.map((item) => (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center space-x-3 px-4 py-2 rounded-lg transition-colors ${isActive(item.path) ? 'font-semibold' : ''
                }`}
              style={{
                backgroundColor: isActive(item.path)
                  ? `rgba(var(--color-brand-primary), 0.1)`
                  : 'transparent',
                color: isActive(item.path)
                  ? `rgb(var(--color-brand-primary))`
                  : `rgb(var(--color-text-secondary))`,
              }}
              onMouseEnter={(e) => {
                if (!isActive(item.path)) {
                  e.currentTarget.style.backgroundColor = `rgb(var(--color-bg-tertiary))`
                }
              }}
              onMouseLeave={(e) => {
                if (!isActive(item.path)) {
                  e.currentTarget.style.backgroundColor = 'transparent'
                }
              }}
            >
              <item.icon size={18} />
              <span className="text-sm">{item.label}</span>
            </Link>
          ))}
        </nav>

        <div
          className="p-4 border-t"
          style={{
            backgroundColor: `rgb(var(--color-bg-primary))`,
            borderColor: `rgb(var(--color-border-light))`,
          }}
        >
          <button
            onClick={handleToggleTheme}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 mb-3 rounded-lg transition-colors text-sm font-medium"
            style={{
              backgroundColor: `rgb(var(--color-bg-tertiary))`,
              color: `rgb(var(--color-text-primary))`,
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.backgroundColor = `rgb(var(--color-bg-hover))`
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.backgroundColor = `rgb(var(--color-bg-tertiary))`
            }}
            title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
          >
            {isDark ? <Sun size={16} /> : <Moon size={16} />}
            <span>{isDark ? 'Light' : 'Dark'}</span>
          </button>
          <div
            className="text-xs"
            style={{ color: `rgb(var(--color-text-secondary))` }}
          >
            <p>API: http://localhost:8000</p>
            <p className="mt-1">Docs: /api/docs</p>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main
        className="flex-1 overflow-auto"
        style={{
          backgroundColor: `rgb(var(--color-bg-secondary))`,
          color: `rgb(var(--color-text-primary))`,
        }}
      >
        <div className="p-8">
          {children}
        </div>
      </main>
    </div>
  )
}
