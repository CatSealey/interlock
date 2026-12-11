import { AxiosInstance, AxiosRequestConfig } from 'axios'
import { apiClient } from '@/api/client'
import type { PagedResult } from '@/types/monitoring'

const HAS_MORE_HEADER = 'x-has-more'

export abstract class BaseApiService {
  protected readonly client: AxiosInstance = apiClient
  protected abstract readonly basePath: string

  protected async get<T>(path: string = '', config?: AxiosRequestConfig) {
  return this.client.get<T>(`${this.basePath}${path}`, config)
  }

  /**
   * GET a paginated list endpoint, pairing the JSON array body with the
   * `X-Has-More` response header. Every paginated monitoring endpoint uses
   * this instead of `get<T[]>` so callers don't each re-derive `hasMore`.
   */
  protected async getPaged<T>(
    path: string,
    page: number,
    pageSize: number,
    config?: AxiosRequestConfig,
  ): Promise<PagedResult<T>> {
    const response = await this.client.get<T[]>(`${this.basePath}${path}`, {
      ...config,
      params: { ...config?.params, page, page_size: pageSize },
    })
    return {
      items: response.data,
      hasMore: response.headers[HAS_MORE_HEADER] === 'true',
    }
  }

  protected async post<T>(path: string = '', data?: any, config?: AxiosRequestConfig) {
  return this.client.post<T>(`${this.basePath}${path}`, data, config)
  }

  protected async put<T>(path: string = '', data?: any, config?: AxiosRequestConfig) {
  return this.client.put<T>(`${this.basePath}${path}`, data, config)
  }

  protected async patch<T>(path: string = '', data?: any, config?: AxiosRequestConfig) {
  return this.client.patch<T>(`${this.basePath}${path}`, data, config)
  }

  protected async delete<T>(path: string = '', config?: AxiosRequestConfig) {
  return this.client.delete<T>(`${this.basePath}${path}`, config)
  }
}
