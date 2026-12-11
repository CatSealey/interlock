export type DocumentContentType = 'markdown' | 'text' | 'html' | 'pdf'

export interface DocumentSummary {
  id: string
  name: string
  category: string
  filename: string
  file_type: string
  content_type: DocumentContentType
  size: number
  modified: string
}

export interface DocumentDetail extends DocumentSummary {
  /** Raw, untrusted text. Never inject `html` content into the DOM. */
  content: string
}

export interface SearchResult extends DocumentSummary {
  occurrences: number
  preview: string
}

export interface SearchResponse {
  query: string
  total: number
  results: SearchResult[]
}

export interface CategorySummary {
  name: string
  document_count: number
  total_size: number
}

export interface KnowledgeBaseInfo {
  total_documents: number
  total_size: number
  most_recent: string | null
  categories: CategorySummary[]
  documents: DocumentSummary[]
}

export interface GuideResponse {
  id: string
  title: string | null
  content: string
}
