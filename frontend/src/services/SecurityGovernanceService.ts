import { BaseApiService } from './BaseApiService'

export interface SecurityDashboard {
    overall_score: number
    gaps: string[]
    pending_reviews: number
    tag_bindings: number
    masking_rules_count: number
    cls: { coverage_percentage: number }
}

export interface TagBinding {
    binding_id: string
    tag_key: string
    tag_value: string
    policy_id: string
    asset_name: string
}

export interface PolicyReview {
    review_id: string
    policy_id: string
    policy_type: string
    submitted_by: string
    state: string
    sql_text: string
}

export type SqlPreviewType = 'RLS' | 'MASKING' | 'TAG'

export interface SqlPreviewItem {
    policy_name: string
    target: string
    statements: string[]
    error: string | null
}

export interface SqlPreview {
    policy_type: SqlPreviewType
    available: boolean
    reason: string | null
    sql: string
    items: SqlPreviewItem[]
}

export class SecurityGovernanceService extends BaseApiService {
    protected readonly basePath = '/api/v1'

    public async getDashboard() {
        const response = await this.get<SecurityDashboard>('/dashboard')
        return response.data
    }

    public async getTaxonomy() {
        const response = await this.get<Record<string, string[]>>('/ddm/taxonomy')
        return response.data
    }

    public async getBindings() {
        const response = await this.get<TagBinding[]>('/ddm/bindings')
        return response.data
    }

    public async bindTag(request: Omit<TagBinding, 'binding_id'>) {
        const response = await this.post<TagBinding>('/ddm/bindings', request)
        return response.data
    }

    public async getReviews() {
        const response = await this.get<PolicyReview[]>('/reviews?pending_only=true')
        return response.data
    }

    public async decideReview(reviewId: string, request: { approved: boolean; actor: string; comment?: string }) {
        const response = await this.post<PolicyReview>(`/reviews/${reviewId}/decision`, request)
        return response.data
    }

    public async resolveConflict(request: { tag_values: string[]; override?: string }) {
        const response = await this.post<{ selected: string | null; conflict: boolean; ranked: Array<[string, number]> }>('/ddm/conflicts', request)
        return response.data
    }

    public async getDiff(request: { before: string; after: string }) {
        const response = await this.post<{ diff: string[] }>('/reviews/diff', request)
        return response.data
    }

    public async removeLineageTag(request: { asset_name: string; confirmed: boolean; second_confirmation: boolean }) {
        const response = await this.post<{ removed: boolean }>('/ddm/lineage/remove', request)
        return response.data
    }

    /** Read-only deployment SQL for the stored policies of one type; never executes. */
    public async getSqlPreview(policyType: SqlPreviewType) {
        const response = await this.get<SqlPreview>(`/policy-review/sql-preview/${policyType}`)
        return response.data
    }

    public async previewPolicy(policyName: string, limit = 50) {
        const response = await this.get<{
            sample_rows: Array<Record<string, unknown>>
            visible_rows: Array<Record<string, unknown>>
            diff: { total_rows: number; visible_rows: number; filtered_rows: number; filtered_percentage: number }
            expression_supported: boolean
        }>(`/rls/policies/${encodeURIComponent(policyName)}/preview`, { params: { limit } })
        return response.data
    }
}
