export interface SetupStageStatus {
    complete: boolean
    message: string
    account?: string
    database?: string
    schema_name?: string
    tables_found?: number
    tables_expected?: number
    account_metadata?: boolean
    governance_admin?: boolean
    invalid_tables?: string[]
}

export interface SetupStatusResponse {
    stage_1: SetupStageStatus
    stage_2: SetupStageStatus
    stage_3: SetupStageStatus
    stage_4: SetupStageStatus
    overall_complete: boolean
    completion_pct: number
}

export interface OperationResponse {
    success: boolean
    message: string
}
