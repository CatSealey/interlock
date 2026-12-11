# Bespoke Approvals & Exception Registry Tab

## 1. Overview & Business Value
The **Bespoke Approvals** tab governs temporary, non-standard, and exception-based access grants. It eliminates the risk of permanent elevated access given for short-term troubleshooting, special analytics projects, or vendor operations by enforcing automatic expiration dates, business justifications, and recertification lifecycles.

---

## 2. Management Difficulties Addressed
* **Permanent "Temporary" Access:** Access granted for a 2-day project remains active indefinitely due to missing expiration mechanisms.
* **Shadow Exception Roles:** Custom roles created to bypass standard RBAC templates without documented business owners or security reviews.
* **Compliance Audit Violations:** Auditors flagging unmanaged access overrides that lack documented business justification and executive sign-off.

---

## 3. Core Governance Features & Controls

### 3.1. Time-Bound Temporary Access Engine (Leases)
* Grant access with built-in TTL (Time-To-Live) constraints ranging from 1 hour to 90 days.
* **Automatic Lease Teardown Daemon:** Scheduled background service that revokes exception grants and drops expired temporary roles precisely when the lease expires.

### 3.2. Bespoke Exception Registry
* Central registry tracking every non-standard role and privilege grant across the organization:
  * Exception ID & Business Justification Log.
  * Requestor, Beneficiary, and Sponsoring Executive.
  * Affected Databases, Schemas, and Sensitivity Classifications.
  * Active Risk Assessment Score (Low, Medium, High, Critical).
  * Lease Expiration Timestamp & Recertification Interval.

### 3.3. Multi-Layered Approval Gates
* Configurable approval routing requiring sequential sign-offs based on calculated risk score:
  * *Step 1:* Immediate Manager Approval.
  * *Step 2:* Data Owner Sign-off (for sensitive datasets).
  * *Step 3:* Information Security / Risk Compliance Approval.

### 3.4. Active Lease Extension & Recertification
* Proactive notification engine alerting beneficiaries 72 hours before lease expiration.
* Requires re-justification and re-approval; failure to recertify results in automatic revocation at cutoff.

---

## 4. Bespoke Exception Request Workflow

```
[Request Temporary Access] ──> [Specify TTL & Justification] ──> [Risk Evaluation Gate]
                                                                          │
[Auto-Revoke on Expiration] <── [Deploy Time-Bound Grant] <── [Multi-Tier Sign-Off]
```
