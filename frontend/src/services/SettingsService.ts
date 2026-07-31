import { BaseApiService } from './BaseApiService'
import type { OperationResponse } from '@/types/setup'

export interface PageSetting {
  visible: boolean;
  tabs?: Record<string, boolean>;
  [key: string]: any;
}

export type AppSettings = Record<string, PageSetting>;

export class SettingsService extends BaseApiService {
  protected readonly basePath = '/api/v1/settings'

  public async getSettings() {
  const response = await this.get<AppSettings>('/')
  return response.data
  }

  public async getConfig() {
  const response = await this.get<Record<string, unknown>>('/config')
  return response.data
  }

  public async updatePageSetting(pageId: string, visible: boolean) {
  const response = await this.post<OperationResponse>(`/${pageId}`, { visible })
  return response.data
  }

  public async saveBatchSettings(settings: Record<string, unknown>) {
  const response = await this.post<OperationResponse>('/batch', { settings })
  return response.data
  }

  public async showAllPages() {
  const response = await this.post<OperationResponse>('/show-all')
  return response.data
  }
}

export const settingsService = new SettingsService()
