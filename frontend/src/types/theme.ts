export interface ThemeLogos {
    small: string
    large: string
    shield: string
}

export interface BgColors {
    primary: string
    secondary: string
    tertiary: string
    hover: string
}

export interface TextColors {
    primary: string
    secondary: string
    tertiary: string
    inverse: string
}

export interface BrandColors {
    primary: string
    light: string
    dark: string
}

export interface BorderColors {
    light: string
    medium: string
}

export interface StatusColors {
    success: string
    warning: string
    error: string
    info: string
}

export interface Theme {
    bg: BgColors
    text: TextColors
    brand: BrandColors
    border: BorderColors
    status: StatusColors
}
