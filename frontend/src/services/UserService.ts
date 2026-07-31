import { BaseApiService } from './BaseApiService'
import { User } from '@/models/User'
import type {
  UserResponse,
  CreateUserRequest,
  UserCredentialResponse,
  PartnerAccessResponse,
  SCIMHealthResponse,
  SCIMStatusResponse,
  SCIMActivityResponse,
  SCIMSummaryResponse
} from '@/types/user'
import type { OperationResponse } from '@/types/setup'

export class UserService extends BaseApiService {
  protected readonly basePath = '/api/v1/user'

  public async getUsers(): Promise<User[]> {
  const response = await this.get<UserResponse[]>('/')
  return response.data.map(user => new User(user))
  }

  public async getUser(userName: string): Promise<User> {
  const response = await this.get<UserResponse>(`/${userName}`)
  return new User(response.data)
  }

  public async createUser(data: CreateUserRequest): Promise<User> {
  const response = await this.post<UserResponse>('/', data)
  return new User(response.data)
  }

  public async disableUser(userName: string) {
  const response = await this.post<OperationResponse>(`/${userName}/disable`)
  return response.data
  }

  public async getCredentials(userName: string) {
  const response = await this.get<UserCredentialResponse[]>(`/${userName}/credentials`)
  return response.data
  }

  public async rotateCredential(userName: string, credentialId: string) {
  const response = await this.post<OperationResponse>(`/${userName}/credentials/${credentialId}/rotate`)
  return response.data
  }

  public async getPartners(userName: string) {
  const response = await this.get<PartnerAccessResponse[]>(`/${userName}/partners`)
  return response.data
  }

  public async getSCIMHealth() {
  const response = await this.get<SCIMHealthResponse>('/scim/health')
  return response.data
  }

  public async getSCIMStatus() {
  const response = await this.get<SCIMStatusResponse>('/scim/status')
  return response.data
  }

  public async getSCIMActivity() {
  const response = await this.get<SCIMActivityResponse[]>('/scim/activity')
  return response.data
  }

  public async getSCIMSummary() {
  const response = await this.get<SCIMSummaryResponse>('/scim/summary')
  return response.data
  }
}

export const userService = new UserService()
