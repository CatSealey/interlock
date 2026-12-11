import { useQuery } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { knowledgeBaseQueryKeys } from '@/api/query-keys'

export function useDocuments(category?: string) {
  const { knowledgeBaseService } = useServices()
  return useQuery({
    queryKey: knowledgeBaseQueryKeys.documents(category),
    queryFn: () => knowledgeBaseService.listDocuments(category),
    staleTime: 60000,
  })
}

export function useDocument(id: string | null) {
  const { knowledgeBaseService } = useServices()
  return useQuery({
    queryKey: knowledgeBaseQueryKeys.document(id ?? ''),
    queryFn: () => knowledgeBaseService.getDocument(id as string),
    enabled: !!id,
    staleTime: 60000,
  })
}

export function useKnowledgeBaseSearch(query: string) {
  const { knowledgeBaseService } = useServices()
  const trimmed = query.trim()
  return useQuery({
    queryKey: knowledgeBaseQueryKeys.search(trimmed),
    queryFn: () => knowledgeBaseService.search(trimmed),
    enabled: trimmed.length > 0,
    staleTime: 60000,
  })
}

export function useKnowledgeBaseInfo() {
  const { knowledgeBaseService } = useServices()
  return useQuery({
    queryKey: knowledgeBaseQueryKeys.info(),
    queryFn: () => knowledgeBaseService.getInfo(),
    staleTime: 60000,
  })
}

/** Fetch a per-page guide. A 404 (no guide for the page) is not retried. */
export function useGuide(guideId: string | undefined, enabled = true) {
  const { knowledgeBaseService } = useServices()
  return useQuery({
    queryKey: knowledgeBaseQueryKeys.guide(guideId ?? ''),
    queryFn: () => knowledgeBaseService.getGuide(guideId as string),
    enabled: enabled && !!guideId,
    staleTime: 300000,
    retry: false,
  })
}
