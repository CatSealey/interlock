# Specification: Vector Index Security & RLS/CLS Mirroring

## Overview

Vector stores index textual data into high-dimensional representations for semantic search. However, standard vector search engines often evaluate queries outside the target database's transactional engine, bypassing established Row-Level Security (RLS) and Column-Level Security (CLS) controls. This module automatically synchronizes table-level access rules with vector index metadata filters.

---

## Architectural Workflow

```text
+-----------------------+     +-----------------------+     +-----------------------+
|  User Query + Context | --> | InterLock Policy Engine| --> |  Target Vector Store  |
+-----------------------+     +-----------------------+     +-----------------------+
                                          |                             |
                                          v                             v
                                Evaluates Source RLS        Applies Dynamic Metadata
                                 & User Role Predicate       Filter (`tenant_id = X`)

```

1. **Index Registration:** InterLock registers vector indexes alongside their parent source database tables.
2. **Predicate Extraction:** Extracts active RLS policy expressions (`WHERE` clause logic) applied to source tables.
3. **Metadata Filter Translation:** Converts database RLS conditions into metadata filter syntax required by the target vector engine.
4. **Runtime Injection:** Enforces converted metadata filters on every similarity search call.

---

## Policy Configuration Engine

### Source-to-Vector Mapping Matrix

| Source Table | Source Column | Vector Index | Security Policy Inherited | Enforcement Mechanism |
| --- | --- | --- | --- | --- |
| `PROD_DB.HR.RESUMES` | `RESUME_TEXT` | `HR_RESUME_VECTOR_IDX` | `RLS_HR_REGION_POLICY` | Dynamic Metadata Filter |
| `FINANCE_DB.PAYROLL.NOTES` | `CLAIM_DETAILS` | `PAYROLL_NOTES_IDX` | `RLS_DEPT_ISOLATION` | Mandatory SQL Join Filter |
| `SUPPORT_DB.TICKETS.MESSAGES` | `CUSTOMER_CHAT` | `SUPPORT_CHAT_IDX` | `CLS_PII_MASKING` | Pre-Embedding Redaction |

### RLS Predicate Translation Logic

**Source Database Policy (SQL):**

```sql
CREATE ROW ACCESS POLICY rls_hr_region AS (user_region VARCHAR)
RETURNS BOOLEAN ->
  CURRENT_ROLE() IN ('HR_ADMIN') OR region = CURRENT_USER_REGION();

```

**Translated Vector Metadata Filter (JSON Payload):**

```json
{
  "vector_search_request": {
    "index_name": "HR_RESUME_VECTOR_IDX",
    "query_vector": [0.012, -0.045, 0.891],
    "top_k": 10,
    "filter": {
      "$or": [
        { "user_role": { "$eq": "HR_ADMIN" } },
        { "region": { "$eq": "NORTH_AMERICA" } }
      ]
    }
  }
}

```

---

## Implementation & Setup

1. **Navigate to Module:** Click **AI Governance** $\rightarrow$ **Vector Security**.
2. **Select Target Index:** Choose an existing vector search index from the platform inventory.
3. **Bind Parent Table:** Link the index to its source relational table if auto-discovery has not linked them.
4. **Enable Policy Sync:** Toggle **Synchronize Source RLS/CLS**.
5. **Verify Coverage:** Run the dry-run test harness to simulate queries under different user roles and verify row exclusion.

---

## Edge Cases & Error Handling

* **Stale Embedding Indexing:** If source table rows are deleted or updated, but vector embeddings remain un-indexed, InterLock applies dynamic runtime key matching to filter out orphaned vector IDs.
* **Unsupported Predicate Types:** If an RLS policy uses complex subqueries that cannot be mapped to vector metadata filters, InterLock flags the index as `COMPLEX_POLICY_FALLBACK` and routes queries through a post-retrieval database verification step.
