"""Pre-built RBAC Templates - Common role structures for different industries"""

import logging
from typing import Optional
from src.domain.rbac.templates import RBACTemplate, TemplateRole, TemplateGrant, TemplateType

logger = logging.getLogger(__name__)


def _create_base_roles() -> list[TemplateRole]:
    """Base roles common to all templates"""
    return [
        TemplateRole(
            name="DATA_LAKE_ENGINEER",
            suffix="_DATA_LAKE_ENG",
            scope="ACCOUNT",
            description="Ingests and manages raw data in the data lake",
            business_owner="data-engineering@company.com"
        ),
        TemplateRole(
            name="ENGINEER",
            suffix="_ENGINEER",
            scope="ACCOUNT",
            description="Transforms data and manages pipelines post-ingestion",
            business_owner="data-engineering@company.com"
        ),
        TemplateRole(
            name="ANALYST",
            suffix="_ANALYST",
            scope="ACCOUNT",
            description="Consumes data and creates analysis in sandpit environments",
            business_owner="analytics@company.com"
        ),
        TemplateRole(
            name="READER",
            suffix="_READER",
            scope="ACCOUNT",
            description="Read-only access to published data",
            business_owner="analytics@company.com"
        ),
        TemplateRole(
            name="METADATA",
            suffix="_METADATA",
            scope="ACCOUNT",
            description="Metadata-only operations for lineage and cataloging",
            business_owner="governance@company.com"
        ),
    ]


def _create_base_grants() -> list[TemplateGrant]:
    """Base role hierarchy common to all templates (Parent inherits from Child)"""
    return [
        TemplateGrant(
            parent_role_name="DATA_LAKE_ENGINEER",
            child_role_name="ENGINEER",
            description="Data Lake Engineers inherit base engineering permissions"
        ),
        TemplateGrant(
            parent_role_name="ENGINEER",
            child_role_name="ANALYST",
            description="Engineers inherit analyst permissions"
        ),
        TemplateGrant(
            parent_role_name="ANALYST",
            child_role_name="READER",
            description="Analysts inherit read-only reader permissions"
        ),
        TemplateGrant(
            parent_role_name="METADATA",
            child_role_name="READER",
            description="Metadata role inherits basic read connectivity"
        ),
    ]


def create_data_platform_template() -> RBACTemplate:
    """Data platform template: base roles + platform-specific admin roles"""
    base_roles = _create_base_roles()
    base_grants = _create_base_grants()

    # Add platform-specific roles
    platform_roles = [
        TemplateRole(
            name="DATA_PLATFORM__OWNER",
            suffix="_PLATFORM_OWNER",
            scope="ACCOUNT",
            description="Platform owner - Full administrative control",
            business_owner="platform-admin@company.com"
        ),
        TemplateRole(
            name="DATA_PLATFORM__PIPELINE_ADMIN",
            suffix="_PIPELINE_ADMIN",
            scope="ACCOUNT",
            description="Manages data pipelines, orchestration, and scheduling",
            business_owner="platform-admin@company.com"
        ),
    ]

    # Add platform-specific grants
    platform_grants = [
        TemplateGrant(
            parent_role_name="SYSADMIN",
            child_role_name="DATA_PLATFORM__OWNER",
            description="Anchor platform to SYSADMIN hierarchy"
        ),
        TemplateGrant(
            parent_role_name="DATA_PLATFORM__OWNER",
            child_role_name="DATA_LAKE_ENGINEER",
            description="Owner inherits data lake engineer permissions"
        ),
        TemplateGrant(
            parent_role_name="DATA_PLATFORM__OWNER",
            child_role_name="DATA_PLATFORM__PIPELINE_ADMIN",
            description="Pipeline admin reports to platform owner"
        ),
        TemplateGrant(
            parent_role_name="DATA_PLATFORM__OWNER",
            child_role_name="METADATA",
            description="Owner inherits metadata permissions"
        ),
    ]

    return RBACTemplate(
        template_type=TemplateType.DATA_PLATFORM,
        name="Data Platform",
        description="Standard data platform with base engineering hierarchy + platform administration",
        documentation="""
        This template provides a standard data platform hierarchy:

        **Base Roles (All Templates)**:
        - `DATA_LAKE_ENGINEER` — Raw data ingestion and management
        - `ENGINEER` — Data transformation and pipeline management (inherits from DATA_LAKE_ENGINEER)
        - `ANALYST` — Data analysis and sandpit objects (inherits from ENGINEER)
        - `READER` — Read-only data access (inherits from ANALYST)
        - `METADATA` — Metadata-only operations for lineage and cataloging

        **Platform-Specific Roles**:
        - `DATA_PLATFORM__OWNER` — Full administrative control
        - `DATA_PLATFORM__PIPELINE_ADMIN` — Manages orchestration and scheduling

        **Hierarchy**:
        ```
        SYSADMIN
          └─ DATA_PLATFORM__OWNER
              ├─ DATA_LAKE_ENGINEER
              │   ├─ ENGINEER
              │   │   ├─ ANALYST
              │   │   │   └─ READER
              ├─ DATA_PLATFORM__PIPELINE_ADMIN
              └─ METADATA
        ```

        **Use Cases**:
        - Data warehouses and lakes
        - Analytics platforms
        - BI/reporting environments
        - Multi-team data organizations
        """,
        roles=base_roles + platform_roles,
        grants=base_grants + platform_grants,
        use_cases=[
            "Data warehouses",
            "Data lakes",
            "Analytics platforms",
            "BI/reporting systems"
        ]
    )


def create_finance_segregated_template() -> RBACTemplate:
    """Finance template: base roles + SoD-compliant finance roles"""
    base_roles = _create_base_roles()
    base_grants = _create_base_grants()

    # Add finance-specific roles
    finance_roles = [
        TemplateRole(
            name="FINANCE__CONTROLLER",
            suffix="_CONTROLLER",
            scope="ACCOUNT",
            description="Finance controller - Full visibility and approval authority",
            business_owner="finance-director@company.com"
        ),
        TemplateRole(
            name="FINANCE__APPROVER",
            suffix="_APPROVER",
            scope="ACCOUNT",
            description="Transaction approver (cannot execute trades - SoD)",
            business_owner="finance-director@company.com"
        ),
        TemplateRole(
            name="FINANCE__EXECUTOR",
            suffix="_EXECUTOR",
            scope="ACCOUNT",
            description="Can execute trades (cannot approve - SoD)",
            business_owner="trading-head@company.com"
        ),
        TemplateRole(
            name="FINANCE__AUDITOR",
            suffix="_AUDITOR",
            scope="ACCOUNT",
            description="Internal auditor - read-only audit access, no execution",
            business_owner="compliance-officer@company.com"
        ),
    ]

    # Add finance-specific grants
    finance_grants = [
        TemplateGrant(
            parent_role_name="SYSADMIN",
            child_role_name="FINANCE__CONTROLLER",
            description="Anchor finance to SYSADMIN hierarchy"
        ),
        TemplateGrant(
            parent_role_name="FINANCE__CONTROLLER",
            child_role_name="FINANCE__APPROVER",
            description="Approver reports to controller"
        ),
        TemplateGrant(
            parent_role_name="FINANCE__CONTROLLER",
            child_role_name="FINANCE__EXECUTOR",
            description="Executor reports to controller"
        ),
        TemplateGrant(
            parent_role_name="FINANCE__CONTROLLER",
            child_role_name="FINANCE__AUDITOR",
            description="Auditor reports to controller"
        ),
    ]

    return RBACTemplate(
        template_type=TemplateType.FINANCE_SEGREGATED,
        name="Finance with Segregation of Duties",
        description="Base hierarchy + finance-specific roles with enforced SoD controls",
        documentation="""
        This template provides finance-specific roles on top of the base hierarchy:

        **Base Roles** (All templates):
        - `DATA_LAKE_ENGINEER`, `ENGINEER`, `ANALYST`, `READER`, `METADATA`

        **Finance-Specific Roles**:
        - `FINANCE__CONTROLLER` — Full authority and oversight
        - `FINANCE__APPROVER` — Approves transactions (cannot execute)
        - `FINANCE__EXECUTOR` — Executes trades (cannot approve)
        - `FINANCE__AUDITOR` — Audit-only access (cannot execute or approve)

        **Segregation of Duties (SoD)**:
        - ❌ APPROVER + EXECUTOR = CONFLICT (cannot combine)
        - ✅ APPROVER + AUDITOR = ALLOWED
        - ✅ EXECUTOR + AUDITOR = ALLOWED
        - ✅ CONTROLLER + Any = ALLOWED

        **Hierarchy**:
        ```
        FINANCE__CONTROLLER (top)
          ├─ DATA_LAKE_ENGINEER (base)
          ├─ FINANCE__APPROVER (SoD: no execution)
          ├─ FINANCE__EXECUTOR (SoD: no approval)
          └─ FINANCE__AUDITOR (audit-only)
        ```

        **Use Cases**:
        - Financial institutions
        - Payment processors
        - Treasury operations
        - Compliance-regulated finance teams
        """,
        roles=base_roles + finance_roles,
        grants=base_grants + finance_grants,
        use_cases=[
            "Financial institutions",
            "Payment systems",
            "Treasury operations",
            "Compliance-regulated organizations"
        ]
    )


def create_healthcare_compliant_template() -> RBACTemplate:
    """Healthcare template: base roles + HIPAA-compliant roles"""
    base_roles = _create_base_roles()
    base_grants = _create_base_grants()

    # Add healthcare-specific roles
    healthcare_roles = [
        TemplateRole(
            name="HEALTHCARE__ADMIN",
            suffix="_ADMIN",
            scope="ACCOUNT",
            description="System administrator - full control and compliance authority",
            business_owner="it-director@hospital.com"
        ),
        TemplateRole(
            name="HEALTHCARE__CLINICIAN",
            suffix="_CLINICIAN",
            scope="ACCOUNT",
            description="Clinician (MD/RN) - patient data access with audit logging",
            business_owner="medical-director@hospital.com"
        ),
        TemplateRole(
            name="HEALTHCARE__PRIVACY_OFFICER",
            suffix="_PRIVACY_OFFICER",
            scope="ACCOUNT",
            description="HIPAA Privacy Officer - compliance oversight",
            business_owner="compliance-officer@hospital.com"
        ),
        TemplateRole(
            name="HEALTHCARE__AUDITOR",
            suffix="_AUDITOR",
            scope="ACCOUNT",
            description="Audit reviewer - audit trail access (no PHI access)",
            business_owner="audit-manager@hospital.com"
        ),
    ]

    # Add healthcare-specific grants
    healthcare_grants = [
        TemplateGrant(
            parent_role_name="HEALTHCARE__ADMIN",
            child_role_name="DATA_LAKE_ENGINEER",
            description="Admin inherits data engineering permissions"
        ),
        TemplateGrant(
            parent_role_name="HEALTHCARE__ADMIN",
            child_role_name="HEALTHCARE__CLINICIAN",
            description="Clinician reports to admin"
        ),
        TemplateGrant(
            parent_role_name="HEALTHCARE__ADMIN",
            child_role_name="HEALTHCARE__PRIVACY_OFFICER",
            description="Privacy officer reports to admin"
        ),
        TemplateGrant(
            parent_role_name="HEALTHCARE__ADMIN",
            child_role_name="HEALTHCARE__AUDITOR",
            description="Auditor reports to admin"
        ),
    ]

    return RBACTemplate(
        template_type=TemplateType.HEALTHCARE_COMPLIANT,
        name="Healthcare HIPAA Compliant",
        description="Base hierarchy + HIPAA-aligned roles with PHI safeguards",
        documentation="""
        This template provides HIPAA-compliant healthcare roles:

        **Base Roles** (All templates):
        - `DATA_LAKE_ENGINEER`, `ENGINEER`, `ANALYST`, `READER`, `METADATA`

        **Healthcare-Specific Roles**:
        - `HEALTHCARE__ADMIN` — System administrator with compliance authority
        - `HEALTHCARE__CLINICIAN` — Doctor/nurse with patient data access
        - `HEALTHCARE__PRIVACY_OFFICER` — HIPAA Privacy Officer
        - `HEALTHCARE__AUDITOR` — Audit-only (no PHI access)

        **HIPAA Compliance Features**:
        - All access to PHI is audit-logged
        - Clinician access restricted by role type
        - Auditor access explicitly excludes PHI
        - Separation of clinical and admin access paths
        - Privacy officer provides compliance oversight

        **Hierarchy**:
        ```
        HEALTHCARE__ADMIN (top)
          ├─ DATA_LAKE_ENGINEER (base)
          ├─ HEALTHCARE__CLINICIAN (PHI access)
          ├─ HEALTHCARE__PRIVACY_OFFICER (compliance)
          └─ HEALTHCARE__AUDITOR (audit-only, no PHI)
        ```

        **Use Cases**:
        - Healthcare systems and EHRs
        - Patient data platforms
        - Clinical analytics
        - Medical research
        - HIPAA-regulated organizations
        """,
        roles=base_roles + healthcare_roles,
        grants=base_grants + healthcare_grants,
        use_cases=[
            "Healthcare systems",
            "Medical records",
            "Patient data platforms",
            "Clinical analytics",
            "HIPAA-regulated organizations"
        ]
    )


def create_government_fed_template() -> RBACTemplate:
    """Government template: base roles + FedRAMP-compliant roles"""
    base_roles = _create_base_roles()
    base_grants = _create_base_grants()

    # Add government-specific roles
    government_roles = [
        TemplateRole(
            name="GOVTECH__AUTHORIZING_OFFICIAL",
            suffix="_AUTHORIZING_OFFICIAL",
            scope="ACCOUNT",
            description="Authorizing Official (AO) - Final approval authority",
            business_owner="agency-director@gov.us"
        ),
        TemplateRole(
            name="GOVTECH__SYSTEM_OWNER",
            suffix="_SYSTEM_OWNER",
            scope="ACCOUNT",
            description="System owner - Full system control and responsibility",
            business_owner="system-manager@gov.us"
        ),
        TemplateRole(
            name="GOVTECH__OPERATOR",
            suffix="_OPERATOR",
            scope="ACCOUNT",
            description="System operator - Day-to-day operational control",
            business_owner="operations-lead@gov.us"
        ),
        TemplateRole(
            name="GOVTECH__AUDITOR",
            suffix="_AUDITOR",
            scope="ACCOUNT",
            description="Compliance auditor - FedRAMP audit authority",
            business_owner="audit-office@gov.us"
        ),
        TemplateRole(
            name="GOVTECH__INCIDENT_RESPONDER",
            suffix="_INCIDENT_RESPONDER",
            scope="ACCOUNT",
            description="Incident response team - Security incident handling",
            business_owner="security-office@gov.us"
        ),
    ]

    # Add government-specific grants
    government_grants = [
        TemplateGrant(
            parent_role_name="GOVTECH__AUTHORIZING_OFFICIAL",
            child_role_name="GOVTECH__SYSTEM_OWNER",
            description="System owner reports to authorizing official"
        ),
        TemplateGrant(
            parent_role_name="GOVTECH__SYSTEM_OWNER",
            child_role_name="DATA_LAKE_ENGINEER",
            description="System owner inherits data engineering permissions"
        ),
        TemplateGrant(
            parent_role_name="GOVTECH__SYSTEM_OWNER",
            child_role_name="GOVTECH__OPERATOR",
            description="Operator reports to system owner"
        ),
        TemplateGrant(
            parent_role_name="GOVTECH__SYSTEM_OWNER",
            child_role_name="GOVTECH__INCIDENT_RESPONDER",
            description="Incident team reports to system owner"
        ),
        TemplateGrant(
            parent_role_name="GOVTECH__AUTHORIZING_OFFICIAL",
            child_role_name="GOVTECH__AUDITOR",
            description="Auditor reports to AO for independence"
        ),
    ]

    return RBACTemplate(
        template_type=TemplateType.GOVERNMENT_FED,
        name="Government FedRAMP Aligned",
        description="Base hierarchy + FedRAMP-compliant roles with authority controls",
        documentation="""
        This template provides FedRAMP-aligned government roles:

        **Base Roles** (All templates):
        - `DATA_LAKE_ENGINEER`, `ENGINEER`, `ANALYST`, `READER`, `METADATA`

        **Government-Specific Roles**:
        - `GOVTECH__AUTHORIZING_OFFICIAL` — Final approval authority (AO)
        - `GOVTECH__SYSTEM_OWNER` — Full system responsibility
        - `GOVTECH__OPERATOR` — Day-to-day operations
        - `GOVTECH__AUDITOR` — FedRAMP audit authority (independent)
        - `GOVTECH__INCIDENT_RESPONDER` — Security incident response

        **FedRAMP Controls Enforced**:
        - Clear separation of duties (AO → Owner → Operator)
        - Auditor independence (reports to AO, not System Owner)
        - Incident response chain of command
        - Full audit logging of all actions
        - Multi-level approval workflows

        **Hierarchy**:
        ```
        GOVTECH__AUTHORIZING_OFFICIAL (top)
          ├─ GOVTECH__SYSTEM_OWNER
          │   ├─ DATA_LAKE_ENGINEER (base)
          │   ├─ GOVTECH__OPERATOR
          │   └─ GOVTECH__INCIDENT_RESPONDER
          └─ GOVTECH__AUDITOR (independent audit)
        ```

        **Use Cases**:
        - Federal agencies
        - Government contractors
        - FedRAMP-certified systems
        - Defense/intelligence systems
        - Compliance-heavy government deployments
        """,
        roles=base_roles + government_roles,
        grants=base_grants + government_grants,
        use_cases=[
            "Federal agencies",
            "Government contractors",
            "FedRAMP systems",
            "Defense/intelligence",
            "Compliance-regulated systems"
        ]
    )


def get_all_templates() -> dict[str, RBACTemplate]:
    """Get all available templates"""
    templates = {
        TemplateType.DATA_PLATFORM.value: create_data_platform_template(),
        TemplateType.FINANCE_SEGREGATED.value: create_finance_segregated_template(),
        TemplateType.HEALTHCARE_COMPLIANT.value: create_healthcare_compliant_template(),
        TemplateType.GOVERNMENT_FED.value: create_government_fed_template(),
    }
    logger.info(f"Loaded {len(templates)} templates: {list(templates.keys())}")
    return templates


def get_template_by_type(template_type: TemplateType) -> Optional[RBACTemplate]:
    """Get a specific template by type"""
    templates = get_all_templates()
    template = templates.get(template_type.value)
    if not template:
        logger.error(f"❌ Template lookup failed for type: {template_type.value}")
    return template
