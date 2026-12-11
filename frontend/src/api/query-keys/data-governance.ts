export const dataGovernanceQueryKeys = {
  all: ['data-governance'] as const,
  summary: () => [...dataGovernanceQueryKeys.all, 'summary'] as const,
  assets: () => [...dataGovernanceQueryKeys.all, 'assets'] as const,
  lineage: () => [...dataGovernanceQueryKeys.all, 'lineage'] as const,
  assetLineage: (assetId: string) => [...dataGovernanceQueryKeys.all, 'lineage', assetId] as const,
  quality: () => [...dataGovernanceQueryKeys.all, 'quality'] as const,
  classifications: () => [...dataGovernanceQueryKeys.all, 'classifications'] as const,
}
