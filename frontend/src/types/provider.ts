/**
 * Which database provider the backend is running against.
 *
 * User-facing copy should use `displayName` rather than hardcoding a vendor
 * name, so the UI follows the configured provider.
 */
export interface ProviderInfo {
  name: string
  display_name: string
}

export interface EnvironmentMetadataResponse {
  provider?: ProviderInfo | null
  environment?: unknown
  warehouses?: unknown[]
  databases?: unknown[]
  error?: string | null
}

/** Used until the backend responds, and if the request fails. */
export const DEFAULT_PROVIDER_DISPLAY_NAME = 'Snowflake'
