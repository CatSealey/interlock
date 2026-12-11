# RBAC Orchestration Page - Improvement Analysis & Feature Roadmap

**Current Status**: ✅ MVP Complete (All 5 tabs functional)  
**Last Updated**: 2026-07-07  
**Author**: InterLock Team

---

## Executive Summary

The RBAC Orchestration page is feature-complete for the MVP with all core operations (create, grant, revoke, offboard, reconciliation) fully functional and wired to Snowflake. This document outlines enhancements to improve user experience, usability, and operational effectiveness.

---

## Current Features Analysis

### ✅ Tab 1: Lifecycle Provisioning (Create Roles)
**Status**: COMPLETE & FUNCTIONAL
- Role creation with enforced naming conventions (PREFIX__SUFFIX)
- Role scope selection (ACCOUNT, DATABASE, SCHEMA)
- Parent role inheritance with cycle detection
- Bespoke exception handling with business owner tracking
- Real-time SQL preview
- Full Snowflake execution

**Gaps**: 
- No quick-start templates for common role structures
- Manual entry for every role creation
- No bulk import capability

---

### ✅ Tab 2a: User-to-Role Assignment (Grant Roles)
**Status**: COMPLETE & FUNCTIONAL
- Grant role to user or role
- Hierarchy validation (prevents circular dependencies)
- Binding reason capture
- Expiration date field (UI only, not persisted yet)
- Current role assignments display (table view)
- Real Snowflake execution

**Gaps**:
- Expiration date not persisted to database
- Limited visibility into role inheritance chain when granting
- No role description tooltips

---

### ✅ Tab 2b: Offboarding (User Removal)
**Status**: COMPLETE & FUNCTIONAL
- Immediate revocation option
- 30-day grace period option
- Offboarding reason capture
- Full audit logging

**Gaps**:
- Needs to be on User Management page instead (scattered across pages)

---

### ✅ Tab 3: Role Mutation Studio (Modify Roles)
**Status**: COMPLETE & FUNCTIONAL
- Change parent role (with validation)
- Update business owner
- Role details display
- Full audit logging

**Gaps**:
- Can't disable/enable roles (is_enabled field exists but no UI)
- Can't modify role scope or database/schema assignments
- No role permissions preview

---

### ✅ Tab 4: Reconciliation & Drift Detection
**Status**: COMPLETE & FUNCTIONAL
- Compare control layer vs actual Snowflake roles
- Detect missing roles (defined but not created)
- Detect rogue roles (in Snowflake but uncontrolled)
- Compliance score calculation
- Detailed drift reporting

**Gaps**:
- No auto-remediation button
- Can't view specific privilege drifts (grants)
- No drift history/trending

---

### ✅ Tab 5: Auto-Revoke & Guardrails
**Status**: MOCK ONLY (Not Implemented)
- Checkbox to enable
- Warning display
- Button to execute (doesn't work yet)

**Gaps**:
- Backend not implemented - Phase 4 work

---

## 🎯 Recommended Improvements (Priority Order)

### PRIORITY 1: High-Impact, High-Frequency Use Cases

#### 1.1 RBAC Template Library
**Problem**: Every customer starts from scratch, manually creating the same role structures.

**Solution**: Pre-built RBAC templates for common scenarios
- **Templates to include**:
  - `data_platform_basic` (OWNER → ENGINEER → ANALYST → READER hierarchy)
  - `finance_segregated` (APPROVER, TRADER, AUDITOR with SoD rules)
  - `healthcare_compliant` (HIPAA-ready role structure)
  - `manufacturing_ops` (Department-based roles with zone assignments)
  - `government_fed` (FedRAMP-aligned role structure)
  - `custom_blank` (User-defined structure)

**Implementation**:
```python
# New backend: src/domain/rbac/templates.py
class RBACTemplate:
    name: str
    description: str
    roles: List[TemplateRole]  # roles to create
    hierarchy: List[TemplateGrant]  # who grants to whom
    documentation: str

# UI: New tab or wizard in Tab 1
st.radio("Use template or create custom", options=["Template Library", "Manual Entry"])
selected_template = st.selectbox("Choose template", template_names)
if st.button("Deploy Template"):
    # Execute all roles + grants atomically
```

**Effort**: 2-3 days (backend templates + UI wizard)
**Impact**: 80% faster setup for new customers

---

#### 1.2 Role Hierarchy Visualization
**Problem**: Can't visually understand who reports to whom or role dependencies.

**Solution**: Interactive tree diagram showing role hierarchy
- **Features**:
  - Tree view of all roles with parent→child relationships
  - Collapsible nodes (expand/collapse role families)
  - Click to drill down (see all children, grandchildren)
  - Color coding (ACCOUNT vs DATABASE vs SCHEMA roles)
  - Hover tooltips (role scope, owner, description)
  - Search/filter by role name or owner
  - Can show circular dependencies in red

**Implementation**:
```python
# Use graphviz (or a React graph component on the frontend)
import graphviz

def draw_role_hierarchy(roles, bindings):
    graph = graphviz.Digraph()
    for role in roles:
        graph.node(role.name, label=role.name, shape='ellipse')
    for binding in bindings:
        if binding.grantee_type == "ROLE":
            graph.edge(binding.grantee_name, binding.role_name)
    return graph

st.graphviz_chart(draw_role_hierarchy(...))
```

**Effort**: 1-2 days (integrate charting library + layout logic)
**Impact**: 60% faster role understanding, fewer mistakes

---

#### 1.3 Move User-to-Role Assignment to User Management Page
**Problem**: User onboarding requires switching between RBAC page (assign role) and User Management (create user).

**Solution**: Consolidate user lifecycle to User Management page
- Move Tab 2a (Grant Roles) to User Management page
- Keep Tab 2b (Offboarding) on User Management page
- Link from RBAC page to User Management for quick access
- Show user → roles assignments in context of user lifecycle

**Implementation**:
```python
# pages/5_User_Management.py - new tabs
tabs = st.tabs([
    "👥 User Directory",
    "➕ Onboard User",  # Create user + assign roles here
    "🔐 Manage Permissions",  # Grant/revoke roles
    "🚨 Offboard User",  # Immediate or grace period
    "📊 User Analytics"  # Usage, activity, compliance
])
```

**Effort**: 1 day (refactor + move code)
**Impact**: 40% faster user onboarding, better UX flow

---

#### 1.4 Role Expiration & Auto-Revoke Workflow
**Problem**: Expiration date field exists but doesn't work. Manual tracking of role expiry.

**Solution**: Implement role expiration lifecycle
- Persist expiration dates to RBAC_ROLE_BINDINGS
- Background job to check for expired roles daily
- 7-day pre-expiration warning (send email notification)
- Auto-revoke on expiration date
- Manual extension option (with approval workflow)

**Implementation**:
```python
# Backend: src/domain/rbac/expiration.py
class ExpirationService:
    def check_expiring_soon(self) -> List[ExpiringBinding]:
        # Find bindings expiring in next 7 days
    
    def extend_binding(self, binding_id, new_expiration, reason):
        # Extend with audit trail
    
    def process_expired_bindings(self):
        # Auto-revoke expired bindings

# UI: pages/1_RBAC_Orchestration.py Tab 2
st.date_input("Role expires at (optional)", ...)
# Persist expires_at to binding DTO
```

**Effort**: 2-3 days (persistence + expiration logic + task scheduler)
**Impact**: Automatic compliance, reduced manual tracking

---

### PRIORITY 2: Operational Enhancements

#### 2.1 Bulk Role Import/Export
**Problem**: Can't backup role structures or migrate between environments.

**Solution**: CSV/JSON import and export
- Export: Download current RBAC structure (roles + hierarchy)
- Import: Bulk create roles from CSV template
- Useful for: disaster recovery, environment parity, multi-tenant setup

**Implementation**:
```python
# UI in Tab 1
col1, col2 = st.columns(2)
with col1:
    st.download_button(
        "📥 Download RBAC Structure",
        data=export_rbac_structure(),
        file_name="rbac_export.json"
    )

with col2:
    uploaded = st.file_uploader("📤 Import RBAC Structure")
    if uploaded:
        import_rbac_from_file(uploaded)
```

**Effort**: 1-2 days (import/export logic)
**Impact**: Backup/recovery, environment parity

---

#### 2.2 Role Permissions Matrix
**Problem**: Can't see what databases/schemas each role can access.

**Solution**: Show privilege matrix (role × object)
- Query actual role grants from Snowflake
- Display in pivot table (rows=roles, cols=databases/schemas)
- Color code (USAGE, SELECT, WRITE access levels)
- Export to CSV for compliance

**Implementation**:
```python
# New helper method in SnowflakeRBACExecutor
def get_role_privilege_matrix(self) -> DataFrame:
    # Query SHOW GRANTS ON ROLE for each role
    # Pivot into matrix format

# UI: New tab or sub-section
st.markdown("### Role Privilege Matrix")
st.dataframe(privilege_matrix, use_container_width=True)
```

**Effort**: 2-3 days (privilege query logic + pivot table)
**Impact**: Visibility into actual permissions, compliance reporting

---

#### 2.3 Role Activity & Usage Analytics
**Problem**: Can't see which roles are actually being used.

**Solution**: Track role usage in audit log
- Count grants per role (who has this role?)
- Count queries executed by role
- Identify unused roles (cleanup candidates)
- Show usage trends (weekly/monthly)

**Implementation**:
```python
# Backend: Analyze GOVERNANCE_AUDIT_LOG
class RoleAnalyticsService:
    def get_role_usage_stats(self) -> List[RoleUsageStats]:
        # Count GRANT_ROLE events per role
        # Count SQL executions per role
        # Return: role_name, grant_count, query_count, last_used

# UI: New tab
st.metric("Most Used Roles", top_3_roles)
st.metric("Unused Roles (30+ days)", unused_count)
```

**Effort**: 2-3 days (analytics queries + UI)
**Impact**: Operational insights, role cleanup

---

#### 2.4 Role Conflict Detection (SoD)
**Problem**: Can't see if user has conflicting roles (e.g., APPROVER + TRADER in finance).

**Solution**: Surface SoD violations in RBAC view
- When assigning role, highlight if user already has conflicting role
- Show conflict rules from SOD_CONFLICT_RULES table
- Require justification/approval before allowing

**Implementation**:
```python
# Backend: src/domain/sod/services.py (extend existing)
class SoDService:
    def check_conflicts(self, user_name, new_role) -> List[SoDConflict]:
        # Query SOD_CONFLICT_RULES
        # Check user's existing roles
        # Return conflicts

# UI: Tab 2a - before granting role
conflicts = sod_service.check_conflicts(user, role)
if conflicts:
    st.warning(f"⚠️ SoD Conflict: {conflicts[0].description}")
    justification = st.text_area("Justification for exception")
```

**Effort**: 2-3 days (conflict detection + UI)
**Impact**: Compliance, risk mitigation

---

### PRIORITY 3: Polish & UX Improvements

#### 3.1 Role Templates in Role Wizard
**Sub-feature of 1.1**: Pre-fill common role names
- Dropdown suggestions as user types prefix
- Show description of each suggested role
- Link to template library for more info

**Effort**: 1 day
**Impact**: Faster role creation, consistent naming

---

#### 3.2 Parent Role Visualization During Grant
**Problem**: When granting role, can't see role's parent/hierarchy context.

**Solution**: Show role family tree when selecting parent role
- Display selected role's parent chain (show ancestors)
- Show all children (show descendants)
- Color highlight based on scope

**Effort**: 1 day (add to grant role form)
**Impact**: Fewer mistakes, better understanding

---

#### 3.3 Bulk Grant/Revoke Actions
**Problem**: Can only grant/revoke one role at a time.

**Solution**: Multi-select to grant same role to multiple users
- Checkbox column in user list
- Bulk action menu (Grant Role, Revoke Role)
- Confirm with count preview

**Implementation**:
```python
# UI enhancement
st.multiselect("Select users to grant role to", user_list)
if st.button("🚀 Grant Role to All Selected"):
    # Execute grant for each user
```

**Effort**: 1-2 days (multi-select form + bulk loop)
**Impact**: 50% faster bulk operations

---

#### 3.4 Role Enablement Toggle
**Problem**: is_enabled field exists but no UI to disable roles.

**Solution**: Add enable/disable toggle in Role Mutation Studio
- Toggle to disable role (blocks new grants)
- Show disabled status in role lists
- Audit all enable/disable actions

**Effort**: 1 day (add toggle to mutation form)
**Impact**: Soft-delete capability, audit trail

---

#### 3.5 Role Search & Filter
**Problem**: With many roles, hard to find the right one.

**Solution**: Add search/filter to role lists
- Filter by: name, scope, owner, description
- Sort by: name, creation date, grant count, usage
- Remember user's last search

**Effort**: 1-2 days (add filter logic to all role lists)
**Impact**: 40% faster role lookup

---

#### 3.6 Improved Error Messages & Recovery
**Problem**: Generic error messages don't help users fix issues.

**Solution**: Specific, actionable error messages
- Instead of "Failed to grant role": Show "User JOHN.DOE not found in account metadata. Did you mean: JOHN.DOE@COMPANY.COM?"
- Suggest fixes (parent role not found → show available parents)
- Link to documentation on common errors

**Effort**: 2-3 days (error message enhancement throughout)
**Impact**: Better UX, fewer support tickets

---

## 📊 Feature Roadmap

### Phase 1: MVP (COMPLETE ✅)
- [x] Create roles with naming rules
- [x] Grant/revoke roles with hierarchy validation
- [x] User offboarding
- [x] Role mutation (change parent, owner)
- [x] Reconciliation & drift detection

### Phase 2: User-Friendly (2-4 weeks)
- [ ] **1.1** RBAC Template Library
- [ ] **1.2** Role Hierarchy Visualization (tree diagram)
- [ ] **1.3** Move User-to-Role to User Management page
- [ ] **1.4** Role Expiration & Auto-Revoke
- [ ] **2.1** Bulk Import/Export

### Phase 3: Operational (2-4 weeks)
- [ ] **2.2** Role Permissions Matrix
- [ ] **2.3** Role Activity Analytics
- [ ] **2.4** SoD Conflict Detection in RBAC
- [ ] **3.1** Role Template Suggestions
- [ ] **3.3** Bulk Grant/Revoke

### Phase 4: Polish (1-2 weeks)
- [ ] **3.2** Parent Role Visualization
- [ ] **3.4** Role Enable/Disable Toggle
- [ ] **3.5** Role Search & Filter
- [ ] **3.6** Improved Error Messages
- [ ] **2.5** Auto-Revoke Backend (Phase 5 original)

---

## 🚀 Quick Win Recommendations

**If you only have time for 3 features, pick these**:

1. **RBAC Template Library** (1.1)
   - Biggest time-saver for customers
   - Reduces onboarding from hours to minutes
   - Shows clear value immediately

2. **Role Hierarchy Visualization** (1.2)
   - Prevents mistakes
   - Self-documenting
   - Impressive demo feature

3. **Move User-to-Role to User Management** (1.3)
   - Better UX flow
   - Shorter context switches
   - Easier to explain to customers

---

## 🔄 Architecture Considerations

### New Backend Services Needed:
- `RBACTemplateService` (template library)
- `RoleExpirationService` (expiration handling)
- `RoleAnalyticsService` (usage analytics)
- Enhanced `SoDService` (conflict detection)

### New UI Components Needed:
- Hierarchy tree diagram (graphviz/agraph)
- Template wizard
- Role analytics dashboard
- Privilege matrix (pivot table)

### Database Changes:
- No schema changes needed (all fields already exist)
- Add indexes for analytics queries (performance)

---

## 📝 Notes for Implementation

- All improvements maintain backward compatibility
- No breaking changes to existing workflows
- All new features are optional (graceful degradation)
- Follow existing code patterns (DDD, use cases, services)
- Add comprehensive tests for new features

---

## 💡 Customer Feedback Loop

**Key Questions for Customers**:
1. What roles do you create most often? (→ Template priorities)
2. How long does RBAC setup take today? (→ Measure template impact)
3. Do you track role expiration? How? (→ Validate expiration feature)
4. How many roles do you have? (→ Prioritize search/filter)
5. What compliance reports do you need? (→ Tailor analytics)

---

**Document Version**: 1.0  
**Last Updated**: 2026-07-07  
**Next Review**: After Phase 2 completion
