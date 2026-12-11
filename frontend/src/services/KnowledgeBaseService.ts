import { BaseApiService } from './BaseApiService'
import type {
  CategorySummary,
  DocumentDetail,
  DocumentSummary,
  GuideResponse,
  KnowledgeBaseInfo,
  SearchResponse,
} from '@/types/knowledge-base'

export class KnowledgeBaseService extends BaseApiService {
  protected readonly basePath = '/api/v1/knowledge-base'

  public async listDocuments(category?: string) {
    const response = await this.get<DocumentSummary[]>('/documents', { params: { category } })
    return response.data
  }

  public async getDocument(id: string) {
    // id is "<category>/<filename>"; encode each segment separately.
    const path = id.split('/').map(encodeURIComponent).join('/')
    const response = await this.get<DocumentDetail>(`/documents/${path}`)
    return response.data
  }

  public async listCategories() {
    const response = await this.get<CategorySummary[]>('/categories')
    return response.data
  }

  public async search(query: string) {
    const response = await this.get<SearchResponse>('/search', { params: { q: query } })
    return response.data
  }

  public async getInfo() {
    const response = await this.get<KnowledgeBaseInfo>('/info')
    return response.data
  }

  public async getGuide(guideId: string) {
    const response = await this.get<GuideResponse>(`/guides/${encodeURIComponent(guideId)}`)
    return response.data
  }
}
