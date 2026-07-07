-- InterLock Native App Setup Script
-- This runs automatically when a client installs the app
-- No manual SQL execution needed

-- ============================================================================
-- 1. CREATE APPLICATION ROLES
-- ============================================================================
CREATE APPLICATION ROLE app_public;

-- ============================================================================
-- 1b. CREATE REGISTRATION CALLBACK PROCEDURE
-- ============================================================================
-- This procedure is triggered when clients bind references (grant permissions)
-- It enables the native Snowflake UI permission wizard instead of manual SQL
CREATE OR REPLACE PROCEDURE core.register_reference(
    ref_name STRING,
    operation STRING,
    ref_or_alias STRING
)
RETURNS STRING
LANGUAGE SQL
AS
$$
BEGIN
    -- System function that binds/removes consumer's object to app placeholder
    SELECT SYSTEM$SYSTEM_REGISTRATION_REFERENCE(:ref_name, :operation, :ref_or_alias);
    RETURN 'Reference ' || operation || ' successful: ' || ref_name;
END;
$$;

-- Grant app_public role permission to execute the registration callback
GRANT USAGE ON PROCEDURE core.register_reference(STRING, STRING, STRING)
  TO APPLICATION ROLE app_public;

-- ============================================================================
-- 2. CREATE INTERNAL SCHEMA FOR APP STATE
-- ============================================================================
CREATE SCHEMA IF NOT EXISTS core;

-- ============================================================================
-- 3. CREATE CONTROL LAYER TABLES (Same as standalone version)
-- ============================================================================

-- RBAC_ROLE_DEFINITIONS: Central registry of all managed roles
CREATE TABLE IF NOT EXISTS core.rbac_role_definitions (
    role_id VARCHAR PRIMARY KEY,
    role_name VARCHAR NOT NULL UNIQUE,
    role_type VARCHAR NOT NULL,
    role_scope VARCHAR NOT NULL,
    parent_role VARCHAR,
    business_owner VARCHAR,
    is_enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- RBAC_ROLE_BINDINGS: User-to-role assignments with expiration
CREATE TABLE IF NOT EXISTS core.rbac_role_bindings (
    binding_id VARCHAR PRIMARY KEY,
    role_id VARCHAR NOT NULL,
    user_name VARCHAR NOT NULL,
    binding_reason VARCHAR,
    binding_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expiration_date TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (role_id) REFERENCES core.rbac_role_definitions(role_id)
);

-- RLS_POLICY_DEFINITIONS: Row-level security policies
CREATE TABLE IF NOT EXISTS core.rls_policy_definitions (
    policy_id VARCHAR PRIMARY KEY,
    policy_name VARCHAR NOT NULL,
    database_name VARCHAR NOT NULL,
    schema_name VARCHAR NOT NULL,
    table_name VARCHAR NOT NULL,
    filter_column VARCHAR NOT NULL,
    filter_expression VARCHAR NOT NULL,
    is_enabled BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SOD_CONFLICT_RULES: Segregation of duties conflict definitions
CREATE TABLE IF NOT EXISTS core.sod_conflict_rules (
    rule_id VARCHAR PRIMARY KEY,
    role_1 VARCHAR NOT NULL,
    role_2 VARCHAR NOT NULL,
    severity VARCHAR NOT NULL,
    description VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- SOD_EXCEPTIONS: SoD exception requests and approvals
CREATE TABLE IF NOT EXISTS core.sod_exceptions (
    exception_id VARCHAR PRIMARY KEY,
    user_name VARCHAR NOT NULL,
    role_1 VARCHAR NOT NULL,
    role_2 VARCHAR NOT NULL,
    justification VARCHAR NOT NULL,
    business_owner VARCHAR,
    compliance_officer VARCHAR,
    approved_date TIMESTAMP,
    expiration_date TIMESTAMP NOT NULL,
    status VARCHAR DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- GOVERNANCE_AUDIT_LOG: Immutable audit trail of all changes
CREATE TABLE IF NOT EXISTS core.governance_audit_log (
    log_id VARCHAR PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    action VARCHAR NOT NULL,
    who VARCHAR NOT NULL,
    what VARCHAR NOT NULL,
    before_state VARCHAR,
    after_state VARCHAR,
    status VARCHAR DEFAULT 'SUCCESS',
    error_message VARCHAR
);

-- USER_PROFILES: User lifecycle and attributes
CREATE TABLE IF NOT EXISTS core.user_profiles (
    user_id VARCHAR PRIMARY KEY,
    email VARCHAR NOT NULL UNIQUE,
    user_type VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- CREDENTIALS_VAULT: Encrypted credential storage
CREATE TABLE IF NOT EXISTS core.credentials_vault (
    credential_id VARCHAR PRIMARY KEY,
    credential_type VARCHAR NOT NULL,
    credential_name VARCHAR NOT NULL,
    encrypted_value VARCHAR NOT NULL,
    expiration_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rotated_at TIMESTAMP
);

-- MONITORING_CONFIGURATION: Configuration settings for monitoring
CREATE TABLE IF NOT EXISTS core.monitoring_configuration (
    config_id VARCHAR PRIMARY KEY,
    setting_key VARCHAR NOT NULL,
    setting_value VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 4. CREATE PERFORMANCE INDEXES
-- ============================================================================
CREATE INDEX IF NOT EXISTS ix_rbac_bindings_role
    ON core.rbac_role_bindings(role_id);

CREATE INDEX IF NOT EXISTS ix_rbac_bindings_user
    ON core.rbac_role_bindings(user_name, is_active);

CREATE INDEX IF NOT EXISTS ix_audit_log_timestamp
    ON core.governance_audit_log(timestamp);

CREATE INDEX IF NOT EXISTS ix_audit_log_action
    ON core.governance_audit_log(action, who);

CREATE INDEX IF NOT EXISTS ix_sod_exceptions_user
    ON core.sod_exceptions(user_name, status);

-- ============================================================================
-- 5. GRANT PERMISSIONS TO APP ROLE
-- ============================================================================
GRANT USAGE ON SCHEMA core TO APPLICATION ROLE app_public;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA core TO APPLICATION ROLE app_public;
GRANT SELECT ON FUTURE TABLES IN SCHEMA core TO APPLICATION ROLE app_public;

-- ============================================================================
-- 6. INITIALIZE CONFIGURATION (Optional)
-- ============================================================================
INSERT OR IGNORE INTO core.monitoring_configuration (config_id, setting_key, setting_value)
VALUES 
    ('CONFIG_001', 'app_version', '1.0.0'),
    ('CONFIG_002', 'initialization_date', CURRENT_TIMESTAMP::VARCHAR),
    ('CONFIG_003', 'enable_monitoring', 'true'),
    ('CONFIG_004', 'audit_retention_days', '90');

-- ============================================================================
-- 7. LOG INITIALIZATION
-- ============================================================================
INSERT INTO core.governance_audit_log (log_id, action, who, what, status)
VALUES (
    CONCAT('INIT_', CURRENT_TIMESTAMP()::VARCHAR, '_', RANDOM()),
    'INITIALIZE_APP',
    'system',
    'InterLock Native App initialized',
    'SUCCESS'
);

-- ============================================================================
-- 8. PRINT SUCCESS MESSAGE
-- ============================================================================
SELECT 'InterLock Native App initialized successfully!' AS message;
