export const monitoringQueryKeys = {
  all: ['monitoring'] as const,
  driftFindings: () => [...monitoringQueryKeys.all, 'drift-findings'] as const,
  manualActivity: (hours?: number) => [...monitoringQueryKeys.all, 'manual-activity', hours] as const,
  periodicReview: (lookbackDays: number) => [...monitoringQueryKeys.all, 'periodic-review', lookbackDays] as const,
  tasks: (hours?: number, page = 1) => [...monitoringQueryKeys.all, 'tasks', hours, page] as const,
  taskDag: (taskName: string) => [...monitoringQueryKeys.all, 'task-dag', taskName] as const,
  alerts: (hours?: number, page = 1) => [...monitoringQueryKeys.all, 'alerts', hours, page] as const,
  pipes: (hours?: number, page = 1) => [...monitoringQueryKeys.all, 'pipes', hours, page] as const,
  trustFindings: (page = 1) => [...monitoringQueryKeys.all, 'trust-findings', page] as const,
  trustScore: () => [...monitoringQueryKeys.all, 'trust-score'] as const,
  accessEvents: (hours?: number, column?: string, page = 1) =>
    [...monitoringQueryKeys.all, 'access-events', hours, column ?? null, page] as const,
  exfiltrationFlags: () => [...monitoringQueryKeys.all, 'exfiltration-flags'] as const,
  lineage: (queryId: string) => [...monitoringQueryKeys.all, 'lineage', queryId] as const,
  loginAnomalies: (hours?: number, page = 1) =>
    [...monitoringQueryKeys.all, 'login-anomalies', hours, page] as const,
  notificationChannels: () => [...monitoringQueryKeys.all, 'notification-channels'] as const,
  deliveryLog: (channelId: string) => [...monitoringQueryKeys.all, 'delivery-log', channelId] as const,
  config: () => [...monitoringQueryKeys.all, 'config'] as const,
  dashboardSummary: () => [...monitoringQueryKeys.all, 'dashboard-summary'] as const,
}
