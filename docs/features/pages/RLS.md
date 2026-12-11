# Row-Level Security (RLS) Policies

## Overview

Row-Level Security (RLS) provides fine-grained control over which rows of data users can access based on their role, department, location, or other contextual attributes. Rather than giving a user access to an entire table, RLS policies ensure users only see rows relevant to their responsibilities.

---

## Purpose & Use Cases

**When to use RLS:**
- Users should see only their own data (e.g., each salesperson sees only their accounts)
- Data is segmented by region, department, or facility (e.g., store managers see only their store)
- Regulatory requirements demand row-level access control (e.g., patient privacy, account restrictions)
- Sensitive data requires strict isolation (e.g., salary data, medical records, trading data)

**RLS Components:**
- **Row Access Policy:** Snowflake object that defines filtering logic
- **Determinant Column:** The column used to filter rows (e.g., ASSIGNED_CLINICIAN, STORE_ID, DEPARTMENT)
- **Policy Expression:** SQL expression that filters rows based on current user/role context
- **Target Table:** The table where the policy is applied

---

## How RLS Works

When a user executes a query against a table with an RLS policy:

1. Snowflake evaluates the row access policy
2. Policy checks the user's current role/context
3. Only rows matching the policy condition are returned
4. Other rows are completely hidden (not just filtered in the application)

**Example Policy Logic:**
```
IF CURRENT_ROLE() = 'CLINICIAN' THEN
  ASSIGNED_CLINICIAN = CURRENT_USER()
ELSE IF CURRENT_ROLE() = 'DEPARTMENT_MANAGER' THEN
  DEPARTMENT = GET_USER_DEPARTMENT(CURRENT_USER())
ELSE IF CURRENT_ROLE() = 'ADMIN' THEN
  TRUE (show all rows)
END IF
```

---

## RLS Policy Design

### Step 1: Identify Tables Needing RLS

**Audit Questions:**
- Does this table contain data that should not be visible to all users?
- Are there rows that only specific users/roles should access?
- Would exposing all rows violate regulations or business policy?

**Common Candidates:**
- Tables with PII (names, emails, phone numbers, SSNs)
- Tables with sensitive financial data (salaries, account numbers, transactions)
- Tables with protected health information (patient data, diagnoses, treatments)
- Tables with confidential business data (pricing, strategy, contracts)
- Tables with user assignment (customer accounts, patient assignments, territory assignments)

### Step 2: Define the Determinant Column

**Determinant Column:** The column used to filter which rows each user can access

**Examples:**
- ASSIGNED_CLINICIAN (each clinician sees patients assigned to them)
- STORE_ID (store manager sees only their store)
- DEPARTMENT_ID (manager sees only their department)
- CUSTOMER_ID (analyst sees only customers in their region)
- CREATED_BY_USER (user sees only records they created)

### Step 3: Design the Policy Logic

**InterLock UI:**
- Click "Data Governance" → "Row-Level Security"
- Select table to protect
- Define policy:
  - Determinant column
  - Role-to-data mapping (which roles see what)
  - Special cases (admins, auditors, etc.)
- Preview data before applying

**Role-to-Data Mapping Examples:**

**Healthcare Example:**
```
Role: CLINICIAN
  → Can see patients where ASSIGNED_CLINICIAN = CURRENT_USER()

Role: DEPARTMENT_MANAGER
  → Can see all patients in their department
  → Uses: DEPARTMENT = USER_ATTRIBUTE('department')

Role: CLINICAL_AUDITOR
  → Can see all rows (audit function)
  → No filtering (but audit-logged)

Role: ADMIN
  → Can see all rows without restriction
```

**Finance Example:**
```
Role: ACCOUNT_MANAGER
  → Can see accounts assigned to them
  → Uses: ACCOUNT_OWNER = CURRENT_USER()

Role: REGIONAL_MANAGER
  → Can see all accounts in their region
  → Uses: REGION = USER_ATTRIBUTE('region')

Role: COMPLIANCE_AUDITOR
  → Can see all rows (compliance review)
  → No filtering

Role: ADMIN
  → Can see all rows
```

**Retail Example:**
```
Role: STORE_MANAGER
  → Can see inventory for their store
  → Uses: STORE_ID = USER_ATTRIBUTE('store_id')

Role: REGIONAL_MANAGER
  → Can see inventory for all stores in region
  → Uses: REGION = USER_ATTRIBUTE('region')

Role: CORPORATE_ANALYST
  → Can see all stores
  → No filtering

Role: ADMIN
  → Can see all data
```

### Step 4: Implement the Policy

**InterLock Policy Creation:**

1. Click "Data Governance" → "RLS" → "Create Policy"
2. Choose target table
3. Name policy (e.g., RLS_PATIENT_DATA, RLS_ACCOUNT_SECURITY)
4. Select determinant column
5. Define roles and their access:
   - Role name
   - Filter condition (SQL expression)
   - Can view all rows? (checkbox for admin-like roles)
6. Test policy with sample users:
   - Select test user
   - Show sample rows they would see
   - Verify filtering correct
7. Apply to production

**Policy Testing:**
```
Test User: JANE_CLINICIAN (role: CLINICIAN)
  Expected: Sees only patients where ASSIGNED_CLINICIAN = 'JANE_CLINICIAN'
  Verify: ✓ Can see 15 assigned patients
  Verify: ✓ Cannot see other clinicians' patients

Test User: ADMIN_USER (role: ADMIN)
  Expected: Sees all patients without filtering
  Verify: ✓ Can see all 500+ patients
```

---

## Advanced RLS Features

### Column Masking (Optional)

Complement RLS with column masking to hide sensitive columns from some roles:

**Example:** PATIENT table has RLS (row filtering) + masking (column hiding)
- CLINICIAN role:
  - Rows: Only their assigned patients (RLS)
  - Columns: Can see clinical columns (diagnosis, medication) but not SSN, insurance (masking)
- BILLING role:
  - Rows: All patients (no RLS)
  - Columns: Can see billing columns (insurance, account balance) but not clinical data (masking)

**InterLock UI:**
- Click "Data Governance" → "Column Masking"
- Select table and column
- Define masking function (redact, hash, replace, etc.)
- Select which roles see masked vs. unmasked values
- Apply

### Multi-Determinant Policies

Some tables need filtering on multiple columns:

**Example: FINANCIAL_TRANSACTION table**
```
User is in DEPARTMENT = 'TRADING'
  AND TRADER_ID = CURRENT_USER()
  → Can see only their trades
  
User is in DEPARTMENT = 'COMPLIANCE'
  → Can see all trades (compliance review, but audit-logged)
```

**InterLock Support:** Multi-condition policies supported through UI

### Attribute-Based Access Control (ABAC)

Use user attributes (stored in Snowflake or IdP) for dynamic filtering:

**Example:**
```
User attribute: REGION = 'North America'
Policy: WHERE OFFICE_REGION = CURRENT_USER_ROLE_ATTRIBUTE('REGION')
Result: User automatically sees only North America data
```

**InterLock:** Integrates with Snowflake attribute mappings

---

## Performance Considerations

**Query Impact:**
- RLS policies add a filter condition to every query
- Performance depends on:
  - Complexity of policy expression
  - Whether determinant column is indexed
  - Number of rows in table

**Optimization Tips:**
1. Index determinant columns
2. Keep policy expressions simple
3. Avoid complex joins or subqueries in policies
4. Test on large tables before production
5. Monitor query performance after enabling RLS

**InterLock Performance Dashboard:**
- Click "Monitoring" → "RLS Performance"
- View:
  - Policies applied
  - Query execution time with/without RLS
  - Rows filtered by policy
  - Performance optimization recommendations

---

## Monitoring & Audit

### RLS Access Tracking

**InterLock tracks:**
- Queries executed against RLS tables
- Which users accessed which rows
- Queries where RLS filter was applied
- Queries attempting to access restricted rows (and being blocked)

**InterLock UI:**
- Click "Monitoring" → "RLS Access"
- View:
  - Access history by table
  - Access history by user
  - Unusual access patterns (e.g., admin accessing data normally restricted)
  - Audit trail for compliance

### Compliance Reporting

**Pre-built Reports:**
- "RLS Effectiveness Report" - Are policies working as designed?
- "RLS Access Summary" - Who accessed what rows?
- "Policy Coverage Report" - Which sensitive tables have RLS?

---

## Migration & Rollout

### Phased Rollout

**Phase 1: Pilot (1-2 weeks)**
- Enable RLS on 1-2 non-critical tables
- Test with small user group
- Verify performance acceptable
- Gather feedback

**Phase 2: Production (2-3 weeks)**
- Enable on all identified tables
- Monitor queries closely
- Support users through adjustment
- Adjust policies based on real usage

**Phase 3: Monitoring (ongoing)**
- Quarterly review of policy effectiveness
- Annual audit of RLS coverage
- Update policies as business changes

### Integration with Existing Queries

**When RLS is enabled:**
- Existing queries automatically filtered
- No query changes needed
- Application-level filtering becomes redundant (can be removed)
- Performance may improve (filtering done at DB level)

---

## Best Practices

1. **Test thoroughly** - Use InterLock test harness before production
2. **Document policies** - Clear documentation of why each policy exists
3. **Keep simple** - Avoid overly complex filter expressions
4. **Monitor performance** - Track query impact after enabling
5. **Review periodically** - Quarterly verification that policies still match business rules
6. **Communicate changes** - Notify users when access changes due to RLS
7. **Handle exceptions** - Document any users who need broader access and why
8. **Audit access** - Use monitoring to detect unauthorized access attempts

---

## Related Features

- **Authentication Policies:** Control how users authenticate
- **Network Policies:** Control where users can access from
- **Data Sensitivity Management:** Classify data to identify RLS candidates
- **Segregation of Duties:** Prevent role conflicts
- **Audit & Compliance:** Track all data access

