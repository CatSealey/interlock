import { ReactNode, useEffect } from 'react'
import { initializeTheme, onThemeChange } from '../utils/themeManager'

interface ThemeProviderProps {
  children: ReactNode
}

export function ThemeProvider({ children }: ThemeProviderProps) {
  useEffect(() => {
    // Initialize theme on mount
    initializeTheme()

    // Listen for theme changes and update CSS variables
    const unsubscribe = onThemeChange(() => {
      // The setTheme function in themeManager already handles CSS variables
    })

    return unsubscribe
  }, [])

  return <>{children}</>
}
