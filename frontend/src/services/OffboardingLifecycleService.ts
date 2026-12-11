import { BaseApiService } from './BaseApiService'
import type {
  DdlPlan,
  OffboardingCase,
  OffboardingCertificate,
  OpenCasePayload,
  OwnedObject,
} from '@/types/user-governance'

/** User Offboarding tab: staged lifecycle, ownership transfer, audit evidence. */
export class OffboardingLifecycleService extends BaseApiService {
  protected readonly basePath = '/api/v1/user-offboarding'

  public async getQueue(): Promise<OffboardingCase[]> {
    const response = await this.get<OffboardingCase[]>('/cases')
    return response.data
  }

  public async openCase(payload: OpenCasePayload): Promise<OffboardingCase> {
    const response = await this.post<OffboardingCase>('/cases', payload)
    return response.data
  }

  public async getCase(userName: string): Promise<OffboardingCase> {
    const response = await this.get<OffboardingCase>(`/cases/${encodeURIComponent(userName)}`)
    return response.data
  }

  public async getOwnedObjects(userName: string): Promise<OwnedObject[]> {
    const response = await this.get<OwnedObject[]>(
      `/cases/${encodeURIComponent(userName)}/owned-objects`,
    )
    return response.data
  }

  public async setReassignmentTarget(
    userName: string,
    targetRole: string,
  ): Promise<OffboardingCase> {
    const response = await this.put<OffboardingCase>(
      `/cases/${encodeURIComponent(userName)}/reassignment-target`,
      { target_role: targetRole },
    )
    return response.data
  }

  public async getStepPlan(userName: string, stepId: string): Promise<DdlPlan> {
    const response = await this.get<DdlPlan>(
      `/cases/${encodeURIComponent(userName)}/steps/${encodeURIComponent(stepId)}/plan`,
    )
    return response.data
  }

  public async executeStep(userName: string, stepId: string): Promise<OffboardingCase> {
    const response = await this.post<OffboardingCase>(
      `/cases/${encodeURIComponent(userName)}/steps/${encodeURIComponent(stepId)}/execute`,
    )
    return response.data
  }

  public async executePipeline(userName: string): Promise<OffboardingCase> {
    const response = await this.post<OffboardingCase>(
      `/cases/${encodeURIComponent(userName)}/execute-pipeline`,
    )
    return response.data
  }

  public async getCertificate(userName: string): Promise<OffboardingCertificate> {
    const response = await this.get<OffboardingCertificate>(
      `/cases/${encodeURIComponent(userName)}/certificate`,
    )
    return response.data
  }
}

export const offboardingLifecycleService = new OffboardingLifecycleService()
