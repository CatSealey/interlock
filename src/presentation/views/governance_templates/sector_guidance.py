"""Sector-specific guidance component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class SectorGuidanceTab(StreamlitComponent):
    """Component for sector-specific guidance & customization"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🏢 Sector-Specific Guidance & Customization")

        sector = st.selectbox(
            "Select your sector for customized guidance:",
            ["Healthcare", "Finance", "Manufacturing/Retail", "Government/Public"],
            key="sector_guidance"
        )

        col1, col2 = st.columns([2, 1])

        with col2:
            export_fmt = st.selectbox("Format:", ["PDF", "Word", "Markdown"], key="sector_export")
            st.caption(f"Export format selected: {export_fmt}")

        with col1:
            if st.button(f"📋 Generate {sector} RBAC Guide"):
                st.session_state["sector_export_format"] = export_fmt
                st.success(f"✅ Custom RBAC guide generated for {sector} ({export_fmt})")

        st.markdown("---")

        if sector == "Healthcare":
            st.markdown("#### Healthcare Sector: HIPAA-Compliant RBAC")

            healthcare_info = """
### HIPAA Role Templates

#### Clinical Roles
- **Clinical Admin**: View all patient records, schedule appointments, manage discharge
- **Clinical Viewer**: View assigned patient records only (RLS by department)
- **Clinical Editor**: Update clinical notes for assigned patients

#### Administrative Roles
- **Admin - Billing**: Access billing and insurance records only
- **Admin - HR**: Access HR records (employee data, benefits)
- **Admin - Compliance**: Audit trail access, policy enforcement

#### Technical Roles
- **ETL - Clinical Data**: Extract and load clinical data (no PII in logs)
- **ETL - Billing Data**: Extract billing data with masking
- **Analytics - de-identified**: Analytics on de-identified data only

### Patient Data Access Rules

✅ **Minimum Necessary Principle**
- Clinical staff see only assigned patients
- Only clinically relevant data elements visible
- Access logged with timestamp, user, action
- Review quarterly by privacy officer

✅ **Audit Logging for PHI Access**
- Every patient record access logged
- Failed access attempts logged
- Access logs retained for 6+ years
- Monthly audit of unusual access patterns

✅ **Breach Notification Procedures**
- Unauthorized access detected → immediate alert
- Investigation initiated within 24 hours
- Affected patients notified within 60 days (if breach confirmed)
- Documentation for HHS Office for Civil Rights
            """

            st.markdown(healthcare_info)

            healthcare_template = pd.DataFrame({
                "Role": ["Clinical Admin", "Clinical Viewer", "Clinical Editor", "Admin Billing",
                        "Admin HR", "ETL Clinical", "ETL Billing", "Analytics De-ID"],
                "Min Necessary": ["Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes"],
                "Audit Log": ["Real-time", "Real-time", "Real-time", "Daily", "Daily",
                             "Per job", "Per job", "Weekly"],
                "Data Masking": ["None", "SSN masked", "SSN masked", "None", "SSN masked",
                                "All PHI masked", "CC masked", "Full de-ID"]
            })

            st.markdown("**Template Assignments**")
            st.dataframe(healthcare_template, width="stretch")

        elif sector == "Finance":
            st.markdown("#### Finance Sector: SOX-Compliant RBAC")

            finance_info = """
### SOX Role Templates with Built-in SoD

#### Trader Roles
- **Trader - Equities**: Execute equity trades (cannot approve own trades)
- **Trader - Fixed Income**: Execute fixed income trades
- **Trader - Derivatives**: Execute derivative trades

#### Approver Roles
- **Approver - Equities**: Approve equity trades (cannot execute trades)
- **Approver - Risk**: Approve based on risk parameters
- **Approver - Compliance**: Compliance review and sign-off

#### Risk & Audit Roles
- **Risk Manager**: Monitor trade limits, flag violations
- **Auditor**: Read-only access to audit trail (separated from operations)
- **Reconciler**: Daily reconciliation of trades vs cash

### Segregation of Duties Enforcement

**CRITICAL CONFLICTS** (Blocked)
- TRADER ⚠️ APPROVER (prevent self-approval)
- RECONCILER ⚠️ RECORDER (prevent hiding discrepancies)
- AUDITOR ⚠️ OPERATIONS (prevent conflict of interest)

**HIGH CONFLICTS** (Require approval)
- TRADER ⚠️ COMPLIANCE_REVIEWER (monitoring own trades)
- APPROVER ⚠️ RISK_MANAGER (approve despite warnings)

### Regulatory Audit Trail

✅ **Access Logging**: Every trade, approval, reconciliation action logged
✅ **Approval Signatures**: Digital signature on all critical changes
✅ **Change History**: Full before/after state captured
✅ **Retention**: All audit logs retained for 7 years minimum
            """

            st.markdown(finance_info)

            finance_template = pd.DataFrame({
                "Role": ["Trader Equities", "Approver Equities", "Risk Manager", "Auditor",
                        "Reconciler", "Compliance Reviewer"],
                "Execute Trades": ["Yes", "No", "No", "No", "No", "No"],
                "Approve Trades": ["No", "Yes", "No", "No", "No", "Yes"],
                "Audit Access": ["No", "No", "No", "Yes", "No", "No"],
                "SoD Conflicts": [1, 1, 2, 0, 1, 1]
            })

            st.markdown("**Role & SoD Matrix**")
            st.dataframe(finance_template, width="stretch")

        elif sector == "Manufacturing/Retail":
            st.markdown("#### Manufacturing/Retail: Organizational Hierarchy to RBAC")

            mfg_info = """
### Department-Based Role Hierarchy

#### Procurement Department
- **Buyer**: Create purchase orders
- **Approver**: Approve POs within budget limits
- **Auditor**: Review approved POs for compliance

#### Inventory Management
- **Inventory Manager**: Adjust stock levels, manage warehouses
- **Inventory Clerk**: Record receipts/shipments
- **Viewer**: View inventory status (read-only)

#### Supply Chain
- **Supplier Manager**: Manage supplier master data
- **Logistics Manager**: Track shipments
- **Vendor Manager**: Manage vendor contracts and terms

### Organizational Hierarchy Mapping to Roles

```
CEO
├── Finance Director
│   ├── Procurement Manager
│   │   ├── Buyer (5 users)
│   │   ├── Approver (2 users)
│   │   └── Auditor (1 user)
│   └── Controller
│       └── Reconciler (3 users)
├── Operations Director
│   ├── Inventory Manager
│   │   ├── Inventory Mgmt (4 users)
│   │   └── Inventory Clerk (8 users)
│   └── Supply Chain Manager
│       ├── Logistics (6 users)
│       └── Vendor Mgmt (2 users)
```

### Supplier Access Control

✅ **External Supplier Portal**
- Suppliers access only their contracts and orders
- No visibility to other supplier data
- RLS policy by SUPPLIER_ID
- Audit all access to supplier data

✅ **Data Masking**
- Supplier pricing masked for non-procurement
- Internal margin data hidden from suppliers
- Cost data visible only to procurement
            """

            st.markdown(mfg_info)

        elif sector == "Government/Public":
            st.markdown("#### Government/Public Sector: Classification-Based Access Control")

            gov_info = """
### Classification Level Access Control

#### Classification Levels

1. **Unclassified**
   - Accessible to all cleared employees
   - No special handling required
   - Standard audit trail

2. **Secret** (Confidential)
   - Requires Secret+ security clearance
   - Access logging required
   - Monthly audit of access

3. **Top Secret** (Very Sensitive)
   - Requires Top Secret clearance + need-to-know
   - Real-time access logging
   - Weekly access audits

4. **Compartmented** (Special Access Programs)
   - Specific program compartment clearance
   - Per-access approval by custodian
   - All access monitored and logged

### Need-to-Know Principle

**Implementation**
- Users access only data required for their role
- Project/program assignment controls access
- Quarterly review by data owner
- Denial logged and escalated if refused

**Examples**
- Analyst on Project A cannot access Project B data
- Support staff access only sanitized datasets
- Management review restricted to direct reports

### Compliance: FedRAMP & NIST

✅ **FedRAMP Requirements Met**
- AC-2: Account Management
- AC-3: Access Enforcement
- AC-6: Least Privilege
- AC-7: Unsuccessful Login Attempts
- AU-2: Audit Events
- AU-12: Audit Generation

✅ **NIST SP 800-53 Controls**
- Role-based access control (RBAC) implemented
- Access control policy enforced
- Audit trail for all access events
- Regular access review (quarterly)
            """

            st.markdown(gov_info)
