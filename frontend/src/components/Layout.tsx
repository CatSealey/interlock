import { ReactNode, useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Home as HomeIcon, Lock, Sun, Moon } from 'lucide-react'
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

        <nav className="mt-8 space-y-2 px-4 flex-1">
          <Link
            to="/"
            className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/')
                ? 'font-semibold'
                : ''
            }`}
            style={{
              backgroundColor: isActive('/') ? `rgba(var(--color-brand-primary), 0.1)` : 'transparent',
              color: isActive('/') ? `rgb(var(--color-brand-primary))` : `rgb(var(--color-text-secondary))`,
            }}
            onMouseEnter={(e) => {
              if (!isActive('/')) {
                e.currentTarget.style.backgroundColor = `rgb(var(--color-bg-tertiary))`
              }
            }}
            onMouseLeave={(e) => {
              if (!isActive('/')) {
                e.currentTarget.style.backgroundColor = 'transparent'
              }
            }}
          >
            <HomeIcon size={20} />
            <span className="font-medium">Home</span>
          </Link>

          <Link
            to="/rbac"
            className={`flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
              isActive('/rbac')
                ? 'font-semibold'
                : ''
            }`}
            style={{
              backgroundColor: isActive('/rbac') ? `rgba(var(--color-brand-primary), 0.1)` : 'transparent',
              color: isActive('/rbac') ? `rgb(var(--color-brand-primary))` : `rgb(var(--color-text-secondary))`,
            }}
            onMouseEnter={(e) => {
              if (!isActive('/rbac')) {
                e.currentTarget.style.backgroundColor = `rgb(var(--color-bg-tertiary))`
              }
            }}
            onMouseLeave={(e) => {
              if (!isActive('/rbac')) {
                e.currentTarget.style.backgroundColor = 'transparent'
              }
            }}
          >
            <Lock size={20} />
            <span className="font-medium">RBAC Orchestration</span>
          </Link>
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
