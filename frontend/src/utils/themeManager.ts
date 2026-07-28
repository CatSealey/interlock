/**
 * Centralized theme management for both UI theme and CSS variables
 */
import { lightTheme, darkTheme } from '../theme/colors'

/**
 * Convert hex color to RGB values
 */
function hexToRgb(hex: string): string {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
  if (result) {
    const r = parseInt(result[1], 16)
    const g = parseInt(result[2], 16)
    const b = parseInt(result[3], 16)
    return `${r} ${g} ${b}`
  }
  return '0 0 0'
}

/**
 * Apply theme colors as CSS variables
 */
export function applyCSSVariables(isDark: boolean) {
  const theme = isDark ? darkTheme : lightTheme
  const root = document.documentElement

  const setCSSVar = (name: string, value: string) => {
    root.style.setProperty(name, value)
  }

  // Background colors
  setCSSVar('--color-bg-primary', hexToRgb(theme.bg.primary))
  setCSSVar('--color-bg-secondary', hexToRgb(theme.bg.secondary))
  setCSSVar('--color-bg-tertiary', hexToRgb(theme.bg.tertiary))
  setCSSVar('--color-bg-hover', hexToRgb(theme.bg.hover))

  // Text colors
  setCSSVar('--color-text-primary', hexToRgb(theme.text.primary))
  setCSSVar('--color-text-secondary', hexToRgb(theme.text.secondary))
  setCSSVar('--color-text-tertiary', hexToRgb(theme.text.tertiary))
  setCSSVar('--color-text-inverse', hexToRgb(theme.text.inverse))

  // Brand colors
  setCSSVar('--color-brand-primary', hexToRgb(theme.brand.primary))
  setCSSVar('--color-brand-light', hexToRgb(theme.brand.light))
  setCSSVar('--color-brand-dark', hexToRgb(theme.brand.dark))

  // Border colors
  setCSSVar('--color-border-light', hexToRgb(theme.border.light))
  setCSSVar('--color-border-medium', hexToRgb(theme.border.medium))

  // Status colors
  setCSSVar('--color-success', hexToRgb(theme.status.success))
  setCSSVar('--color-warning', hexToRgb(theme.status.warning))
  setCSSVar('--color-error', hexToRgb(theme.status.error))
  setCSSVar('--color-info', hexToRgb(theme.status.info))
}

/**
 * Detect if dark mode is currently active
 */
export function isDarkMode(): boolean {
  return document.documentElement.classList.contains('dark')
}

/**
 * Set theme to dark or light
 */
export function setTheme(isDark: boolean) {
  const htmlElement = document.documentElement

  if (isDark) {
    htmlElement.classList.add('dark')
    localStorage.setItem('theme', 'dark')
  } else {
    htmlElement.classList.remove('dark')
    localStorage.setItem('theme', 'light')
  }

  // Apply CSS variables
  applyCSSVariables(isDark)
}

/**
 * Toggle between light and dark themes
 */
export function toggleTheme() {
  const newIsDark = !isDarkMode()
  setTheme(newIsDark)
  return newIsDark
}

/**
 * Initialize theme from localStorage or system preference
 */
export function initializeTheme() {
  const saved = localStorage.getItem('theme')

  if (saved === 'light') {
    setTheme(false)
  } else if (saved === 'dark') {
    setTheme(true)
  } else {
    // Use system preference
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
    setTheme(prefersDark)
  }
}

/**
 * Listen for theme changes
 */
export function onThemeChange(callback: (isDark: boolean) => void): () => void {
  // Listen for class changes on HTML element
  const observer = new MutationObserver(() => {
    callback(isDarkMode())
  })

  observer.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['class'],
  })

  return () => observer.disconnect()
}
