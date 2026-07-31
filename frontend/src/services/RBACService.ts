import { BaseApiService } from './BaseApiService'
import { RBACRole } from '@/models/RBACRole'
import type {
  CreateRoleRequest,
  CreateRoleResponse,
  GrantRoleRequest,
  GrantRoleResponse,
  OffboardUserRequest,
  OffboardUserResponse,
  DeployTemplateRequest,
  DeployTemplateResponse,
  RoleHierarchyResponse,
  RoleDefinition,
  ReconciliationDriftResponse,
  RemediateDriftRequest,
  RemediateDriftResponse,
  TemplatesResponse
} from '@/types/rbac'

export class RBACService extends BaseApiService {
  protected readonly basePath = '/api/v1/rbac'

  public async getRoles(): Promise<RBACRole[]> {
  const response = await this.get<RoleDefinition[]>('/roles')
  return response.data.map(role => new RBACRole(role))
  }

  public async createRole(data: CreateRoleRequest) {
  const response = await this.post<CreateRoleResponse>('/roles', data)
  return response.data
  }

  public async grantRole(data: GrantRoleRequest) {
  const response = await this.post<GrantRoleResponse>('/roles/grant', data)
  return response.data
  }

  public async offboardUser(data: OffboardUserRequest) {
  const response = await this.post<OffboardUserResponse>('/users/offboard', data)
  return response.data
  }

  public async deployTemplate(data: DeployTemplateRequest) {
  const response = await this.post<DeployTemplateResponse>('/templates/deploy', data)
  return response.data
  }

  public async getRoleHierarchy() {
  const response = await this.get<RoleHierarchyResponse>('/roles/hierarchy')
  return response.data
  }

  public async getReconciliationDrift() {
  const response = await this.get<ReconciliationDriftResponse>('/reconciliation/drift')
  return response.data
  }

  public async remediateDrift(data: RemediateDriftRequest) {
  const response = await this.post<RemediateDriftResponse>('/reconciliation/remediate', data)
  return response.data
  }

  public async getTemplates() {
  const response = await this.get<TemplatesResponse>('/templates')
  return response.data
  }
}

export const rbacService = new RBACService()
