import { useQuery, useMutation, useQueryClient, keepPreviousData } from '@tanstack/react-query'
import { useServices } from '@/contexts/ServiceContext'
import { monitoringQueryKeys } from '@/api/query-keys'
import type {
  ModifyConditionRequest,
  TestConditionRequest,
  RemediateFindingRequest,
  CreateChannelRequest,
  ExceptionRequest,
  UpdateConfigRequest,
} from '@/types/monitoring'

// ── RBAC Drift ──────────────────────────────────────────────────────────

export function useDriftFindings() {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.driftFindings(),
    queryFn: () => monitoringService.getDriftFindings(),
    staleTime: 30000,
  })
}

export function useRunDriftScan() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: () => monitoringService.runDriftScan(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.driftFindings() })
    },
  })
}

export function useRemediateFinding() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ findingId, request }: { findingId: string; request: RemediateFindingRequest }) =>
      monitoringService.remediateFinding(findingId, request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.driftFindings() })
    },
  })
}

export function useManualActivity(hours?: number) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.manualActivity(hours),
    queryFn: () => monitoringService.getManualActivity(hours),
    staleTime: 30000,
  })
}

export function usePeriodicReview(lookbackDays = 7) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.periodicReview(lookbackDays),
    queryFn: () => monitoringService.getPeriodicReview(lookbackDays),
    staleTime: 60000,
  })
}

// ── Task Monitoring ─────────────────────────────────────────────────────

export function useTasks(hours?: number, page = 1) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.tasks(hours, page),
    queryFn: () => monitoringService.getTasks(hours, page),
    staleTime: 15000,
    placeholderData: keepPreviousData,
  })
}

export function useTaskDag(taskName: string | null) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.taskDag(taskName ?? ''),
    queryFn: () => monitoringService.getTaskDag(taskName as string),
    enabled: !!taskName,
  })
}

function useTaskControlMutation(
  action: (service: ReturnType<typeof useServices>['monitoringService'], taskName: string) => Promise<unknown>,
) {
  const services = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (taskName: string) => action(services.monitoringService, taskName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

export function useResumeTask() {
  return useTaskControlMutation((service, taskName) => service.resumeTask(taskName))
}

export function useSuspendTask() {
  return useTaskControlMutation((service, taskName) => service.suspendTask(taskName))
}

export function useExecuteTask() {
  return useTaskControlMutation((service, taskName) => service.executeTask(taskName))
}

// ── Alert Monitoring ────────────────────────────────────────────────────

export function useAlerts(hours?: number, page = 1) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.alerts(hours, page),
    queryFn: () => monitoringService.getAlerts(hours, page),
    staleTime: 15000,
    placeholderData: keepPreviousData,
  })
}

export function useResumeAlert() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (alertName: string) => monitoringService.resumeAlert(alertName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

export function useSuspendAlert() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (alertName: string) => monitoringService.suspendAlert(alertName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

export function useModifyAlertCondition() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ alertName, request }: { alertName: string; request: ModifyConditionRequest }) =>
      monitoringService.modifyAlertCondition(alertName, request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

export function useTestAlertCondition() {
  const { monitoringService } = useServices()
  return useMutation({
    mutationFn: ({ alertName, request }: { alertName: string; request: TestConditionRequest }) =>
      monitoringService.testAlertCondition(alertName, request),
  })
}

// ── Data Ingestion ──────────────────────────────────────────────────────

export function usePipes(hours?: number, page = 1) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.pipes(hours, page),
    queryFn: () => monitoringService.getPipes(hours, page),
    staleTime: 15000,
    placeholderData: keepPreviousData,
  })
}

export function useRefreshPipe() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (pipeName: string) => monitoringService.refreshPipe(pipeName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

export function usePausePipe() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (pipeName: string) => monitoringService.pausePipe(pipeName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

export function useResumePipe() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (pipeName: string) => monitoringService.resumePipe(pipeName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

// ── Trust Center ────────────────────────────────────────────────────────

export function useTrustFindings(page = 1) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.trustFindings(page),
    queryFn: () => monitoringService.getTrustFindings(page),
    staleTime: 30000,
    placeholderData: keepPreviousData,
  })
}

export function useTrustScore() {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.trustScore(),
    queryFn: () => monitoringService.getTrustScore(),
    staleTime: 30000,
  })
}

export function useApproveTrustException() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ findingId, request }: { findingId: string; request: ExceptionRequest }) =>
      monitoringService.approveTrustException(findingId, request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.trustFindings() })
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.trustScore() })
    },
  })
}

// ── Access History ──────────────────────────────────────────────────────

export function useAccessEvents(hours?: number, column?: string, page = 1) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.accessEvents(hours, column, page),
    queryFn: () => monitoringService.getAccessEvents(hours, column, page),
    staleTime: 15000,
    placeholderData: keepPreviousData,
  })
}

export function useExfiltrationFlags() {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.exfiltrationFlags(),
    queryFn: () => monitoringService.getExfiltrationFlags(),
    staleTime: 15000,
  })
}

export function useLineage(queryId: string | null) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.lineage(queryId ?? ''),
    queryFn: () => monitoringService.getLineage(queryId as string),
    enabled: !!queryId,
  })
}

// ── Login History ───────────────────────────────────────────────────────

export function useLoginAnomalies(hours?: number, page = 1) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.loginAnomalies(hours, page),
    queryFn: () => monitoringService.getLoginAnomalies(hours, page),
    staleTime: 15000,
    placeholderData: keepPreviousData,
  })
}

export function useBlockIp() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (ipAddress: string) => monitoringService.blockIp(ipAddress),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.all })
    },
  })
}

// ── Notifications ───────────────────────────────────────────────────────

export function useNotificationChannels() {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.notificationChannels(),
    queryFn: () => monitoringService.getNotificationChannels(),
    staleTime: 30000,
  })
}

export function useCreateNotificationChannel() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: CreateChannelRequest) => monitoringService.createNotificationChannel(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.notificationChannels() })
    },
  })
}

export function useTestNotificationChannel() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (channelId: string) => monitoringService.testNotificationChannel(channelId),
    onSuccess: (_data, channelId) => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.deliveryLog(channelId) })
    },
  })
}

export function useDeliveryLog(channelId: string | null) {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.deliveryLog(channelId ?? ''),
    queryFn: () => monitoringService.getDeliveryLog(channelId as string),
    enabled: !!channelId,
  })
}

// ── Config / Dashboard ──────────────────────────────────────────────────

export function useMonitoringConfig() {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.config(),
    queryFn: () => monitoringService.getConfig(),
    staleTime: 60000,
  })
}

export function useUpdateMonitoringConfig() {
  const { monitoringService } = useServices()
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (request: UpdateConfigRequest) => monitoringService.updateConfig(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.config() })
      queryClient.invalidateQueries({ queryKey: monitoringQueryKeys.dashboardSummary() })
    },
  })
}

export function useDashboardSummary() {
  const { monitoringService } = useServices()
  return useQuery({
    queryKey: monitoringQueryKeys.dashboardSummary(),
    queryFn: () => monitoringService.getDashboardSummary(),
    staleTime: 30000,
  })
}
