/**
 * Detect the current theme and return theme-aware logo paths.
 * Uses prefers-color-scheme media query to detect dark/light mode.
 */

export interface ThemeLogos {
  small: string
  large: string
  shield: string
}

const LIGHT_LOGOS: ThemeLogos = {
  small: '/assets/InterLockColour.png',
  large: '/assets/InterLockLargeColour.png',
  shield: '/assets/InterLockShieldColour.png',
}

const DARK_LOGOS: ThemeLogos = {
  small: '/assets/InterLockWhite.png',
  large: '/assets/InterLockLargeWhite.png',
  shield: '/assets/InterLockShieldWhite.png',
}

/**
 * Detect if the current theme is dark based on HTML class
 */
export function isDarkMode(): boolean {
  return document.documentElement.classList.contains('dark')
}

/**
 * Get theme-aware logos based on current theme
 */
export function detectTheme(): ThemeLogos {
  return isDarkMode() ? DARK_LOGOS : LIGHT_LOGOS
}

/**
 * Get a specific logo by type and theme
 */
export function getLogoPath(type: 'small' | 'large' | 'shield' = 'large'): string {
  const logos = detectTheme()
  return logos[type]
}

