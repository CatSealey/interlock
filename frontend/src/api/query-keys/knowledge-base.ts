export const knowledgeBaseQueryKeys = {
  all: ['knowledge-base'] as const,
  documents: (category?: string) => [...knowledgeBaseQueryKeys.all, 'documents', category ?? null] as const,
  document: (id: string) => [...knowledgeBaseQueryKeys.all, 'document', id] as const,
  categories: () => [...knowledgeBaseQueryKeys.all, 'categories'] as const,
  search: (query: string) => [...knowledgeBaseQueryKeys.all, 'search', query] as const,
  info: () => [...knowledgeBaseQueryKeys.all, 'info'] as const,
  guide: (guideId: string) => [...knowledgeBaseQueryKeys.all, 'guide', guideId] as const,
}
