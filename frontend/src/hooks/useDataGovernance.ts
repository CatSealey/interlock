import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { dataGovernanceQueryKeys } from '@/api/query-keys'
import type {
  ApplyLabelRequest,
  CreateClassificationRequest,
  RecordQualityMetricRequest,
  RegisterAssetRequest,
  TrackLineageRequest,
} from '@/types/data-governance'

export function useGovernanceSummary() {
  const { dataGovernanceService } = useServices()
  return useQuery({
    queryKey: dataGovernanceQueryKeys.summary(),
    queryFn: () => dataGovernanceService.getSummary(),
    staleTime: 30000,
  })
}

export function useDataAssets() {
  const { dataGovernanceService } = useServices()
  return useQuery({
    queryKey: dataGovernanceQueryKeys.assets(),
    queryFn: () => dataGovernanceService.getAssets(),
    staleTime: 30000,
  })
}

export function useLineageFlows() {
  const { dataGovernanceService } = useServices()
  return useQuery({
    queryKey: dataGovernanceQueryKeys.lineage(),
    queryFn: () => dataGovernanceService.getLineage(),
    staleTime: 30000,
  })
}

export function useAssetLineage(assetId: string | null) {
  const { dataGovernanceService } = useServices()
  return useQuery({
    queryKey: dataGovernanceQueryKeys.assetLineage(assetId ?? ''),
    queryFn: () => dataGovernanceService.getAssetLineage(assetId as string),
    enabled: !!assetId,
  })
}

export function useQualityMetrics() {
  const { dataGovernanceService } = useServices()
  return useQuery({
    queryKey: dataGovernanceQueryKeys.quality(),
    queryFn: () => dataGovernanceService.getQualityMetrics(),
    staleTime: 30000,
  })
}

export function useClassifications() {
  const { dataGovernanceService } = useServices()
  return useQuery({
    queryKey: dataGovernanceQueryKeys.classifications(),
    queryFn: () => dataGovernanceService.getClassifications(),
    staleTime: 30000,
  })
}

function useInvalidatingMutation<TVars, TData>(fn: (vars: TVars) => Promise<TData>) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: fn,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: dataGovernanceQueryKeys.all })
    },
  })
}

export function useRegisterAsset() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation((req: RegisterAssetRequest) => dataGovernanceService.registerAsset(req))
}

export function useDeleteAsset() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation((assetId: string) => dataGovernanceService.deleteAsset(assetId))
}

export function useApplyLabel() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation(({ assetId, request }: { assetId: string; request: ApplyLabelRequest }) =>
    dataGovernanceService.applyLabel(assetId, request),
  )
}

export function useTrackLineage() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation((req: TrackLineageRequest) => dataGovernanceService.trackLineage(req))
}

export function useDeleteLineage() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation((lineageId: string) => dataGovernanceService.deleteLineage(lineageId))
}

export function useRecordQualityMetric() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation((req: RecordQualityMetricRequest) =>
    dataGovernanceService.recordQualityMetric(req),
  )
}

export function useCreateClassification() {
  const { dataGovernanceService } = useServices()
  return useInvalidatingMutation((req: CreateClassificationRequest) =>
    dataGovernanceService.createClassification(req),
  )
}
