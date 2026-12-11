import { BaseApiService } from './BaseApiService'
import type {
  NetworkPolicy,
  AuthPolicy,
  CreateNetworkPolicyRequest,
  CreateAuthPolicyRequest,
  Identity,
  RemediateIdentityRequest,
  NetworkSubnet,
  PurgeStaleIPRequest,
  AuditEvent,
  ExportAuditRequest,
  ExportAuditResponse,
  ServicePrincipal,
  RegisterServicePrincipalRequest,
  RotateKeyPairRequest,
  Session,
  DriftEvent,
  EvidencePack,
  GenerateEvidencePackRequest,
  ActionResponse,
} from '@/types/auth-network'

export class AuthNetworkService extends BaseApiService {
  protected readonly basePath = '/api/v1/auth_network'

  // Network policies
  public async getNetworkPolicies() {
    const response = await this.get<NetworkPolicy[]>('/network-policies')
    return response.data
  }

  public async createNetworkPolicy(data: CreateNetworkPolicyRequest) {
    const response = await this.post<NetworkPolicy>('/network-policies', data)
    return response.data
  }

  public async deleteNetworkPolicy(policyId: string) {
    const response = await this.delete<ActionResponse>(`/network-policies/${encodeURIComponent(policyId)}`)
    return response.data
  }

  // Auth policies
  public async getAuthPolicies() {
    const response = await this.get<AuthPolicy[]>('/auth-policies')
    return response.data
  }

  public async createAuthPolicy(data: CreateAuthPolicyRequest) {
    const response = await this.post<AuthPolicy>('/auth-policies', data)
    return response.data
  }

  public async deleteAuthPolicy(policyId: string) {
    const response = await this.delete<ActionResponse>(`/auth-policies/${encodeURIComponent(policyId)}`)
    return response.data
  }

  // Identities
  public async getIdentities() {
    const response = await this.get<Identity[]>('/identities')
    return response.data
  }

  public async remediateIdentity(userName: string, request: RemediateIdentityRequest) {
    const response = await this.post<Identity>(
      `/identities/${encodeURIComponent(userName)}/remediate`,
      request,
    )
    return response.data
  }

  // Network explorer
  public async getNetworkTopology() {
    const response = await this.get<NetworkSubnet[]>('/network-explorer/topology')
    return response.data
  }

  public async purgeStaleIp(cidr: string, request: PurgeStaleIPRequest) {
    const response = await this.post<ActionResponse>(
      `/network-explorer/${encodeURIComponent(cidr)}/purge`,
      request,
    )
    return response.data
  }

  // Audit
  public async getAuditEvents(hours = 24) {
    const response = await this.get<AuditEvent[]>('/audit/events', { params: { hours } })
    return response.data
  }

  public async exportAudit(request: ExportAuditRequest) {
    const response = await this.post<ExportAuditResponse>('/audit/export', request)
    return response.data
  }

  // Service principals
  public async getServicePrincipals() {
    const response = await this.get<ServicePrincipal[]>('/service-principals')
    return response.data
  }

  public async registerServicePrincipal(request: RegisterServicePrincipalRequest) {
    const response = await this.post<ServicePrincipal>('/service-principals', request)
    return response.data
  }

  public async rotateKeyPair(accountId: string, request: RotateKeyPairRequest) {
    const response = await this.post<ServicePrincipal>(
      `/service-principals/${encodeURIComponent(accountId)}/rotate-key`,
      request,
    )
    return response.data
  }

  // Sessions
  public async getSessions() {
    const response = await this.get<Session[]>('/sessions')
    return response.data
  }

  public async killSession(sessionId: string) {
    const response = await this.post<ActionResponse>(`/sessions/${encodeURIComponent(sessionId)}/kill`)
    return response.data
  }

  // Compliance
  public async getCompliancePosture() {
    const response = await this.get<DriftEvent[]>('/compliance/posture')
    return response.data
  }

  public async generateEvidencePack(request: GenerateEvidencePackRequest) {
    const response = await this.post<EvidencePack>('/compliance/evidence-pack', request)
    return response.data
  }
}

export const authNetworkService = new AuthNetworkService()
