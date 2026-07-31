/**
 * Company color configuration for light and dark themes.
 * Customize these colors to match your company branding.
 */
import type { Theme } from '@/types/theme'

export const lightTheme: Theme = {
  // Background colors
  bg: {
    primary: '#ffffff',
    secondary: '#f8fafc',
    tertiary: '#f1f5f9',
    hover: '#e2e8f0',
  },
  // Text colors
  text: {
    primary: '#0f172a',
    secondary: '#64748b',
    tertiary: '#94a3b8',
    inverse: '#ffffff',
  },
  // Brand colors
  brand: {
    primary: '#0ea5e9',
    light: '#38bdf8',
    dark: '#0284c7',
  },
  // Border colors
  border: {
    light: '#e2e8f0',
    medium: '#cbd5e1',
  },
  // Status colors
  status: {
    success: '#16a34a',
    warning: '#ea580c',
    error: '#dc2626',
    info: '#0284c7',
  },
}

export const darkTheme: Theme = {
  // Background colors
  bg: {
    primary: '#0f172a',
    secondary: '#1e293b',
    tertiary: '#334155',
    hover: '#475569',
  },
  // Text colors
  text: {
    primary: '#f1f5f9',
    secondary: '#cbd5e1',
    tertiary: '#94a3b8',
    inverse: '#0f172a',
  },
  // Brand colors
  brand: {
    primary: '#0284c7',
    light: '#0ea5e9',
    dark: '#0369a1',
  },
  // Border colors
  border: {
    light: '#475569',
    medium: '#334155',
  },
  // Status colors
  status: {
    success: '#22c55e',
    warning: '#fb923c',
    error: '#ef4444',
    info: '#0284c7',
  },
}
