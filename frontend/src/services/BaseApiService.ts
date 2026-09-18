import { AxiosInstance, AxiosRequestConfig } from 'axios'
import { apiClient } from '@/api/client'

export abstract class BaseApiService {
  protected readonly client: AxiosInstance = apiClient
  protected abstract readonly basePath: string

  protected async get<T>(path: string = '', config?: AxiosRequestConfig) {
  return this.client.get<T>(`${this.basePath}${path}`, config)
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
