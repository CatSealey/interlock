# Specification: Agent Scope & Text-to-SQL Guardrails

## Overview

Text-to-SQL models and autonomous data agents translate natural language queries into executable database statements. Operating with broad database privileges creates catastrophic risks, including unintended data drops, broad table scans, or prompt-injection-driven privilege escalation. This module acts as an inline proxy and AST parser, enforcing deterministic safety boundaries on agent-generated queries.

---

## Guardrail Architecture

```text
+-------------------+     +--------------------+     +---------------------+
| LLM Generated SQL | --> |  InterLock AST     | --> | Allowed: Execution  |
|    Statement      |     | Security Evaluator |     +---------------------+
+-------------------+     +--------------------+     | Blocked: Security   |
                                                     | Exception Logged    |
                                                     +---------------------+

```

---

## Core Operational Controls

### Statement Type Restrictions

Agent execution accounts are constrained by strict statement evaluation rules:

* **Allowed:** `SELECT` statements against explicitly whitelisted tables/views.
* **Blocked:** `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, `GRANT`, `REVOKE`.
* **Blocked System Functions:** Platform execution procedures (e.g., `SYSTEM$ABORT_SESSION`, `pg_sleep`).

### Query AST Parsing & Analysis

Every agent-generated SQL string is parsed into an Abstract Syntax Tree (AST) before database submission to evaluate:

1. **Table Whitelist Verification:** Ensures referenced tables match the agent's authorized schema scope.
2. **Join Depth Validation:** Limits maximum joined tables ($\le 3$) to prevent runaway CPU/memory utilization.
3. **Cartesian Product Interception:** Blocks queries missing explicit `JOIN` ON-conditions or `WHERE` clauses.
4. **Row Boundary Enforcement:** Injects a mandatory `LIMIT` clause (default: $LIMIT \le 100$) if omitted by the model.

---

## Implementation Example

### Agent Policy Configuration

```json
{
  "agent_policy": {
    "agent_role": "AGENT_ANALYTICS_READER",
    "allowed_schemas": ["SALES_DB.ANALYTICS"],
    "max_execution_time_seconds": 10,
    "enforce_max_row_limit": 100,
    "disallow_full_table_scans": true,
    "blocked_keywords": ["INFORMATION_SCHEMA", "SYSTEM$", "BENCHMARK"]
  }
}

```

### Interception Scenario

**Agent Attempted Query (Prompt Injection Attack):**

```sql
SELECT * FROM SALES_DB.ANALYTICS.ORDERS; DROP TABLE SALES_DB.ANALYTICS.CUSTOMERS; --

```

**InterLock Guardrail Action:**

* **AST Analysis:** Multi-statement query detected; `DROP TABLE` statement identified.
* **Action:** Execution **BLOCKED**.
* **Audit Result:** High-severity security event logged under `AGENT_INJECTION_ATTEMPT`.
* **Response returned to Agent:** `"Query execution rejected: Multi-statement execution and DDL commands are prohibited."`

---

## Best Practices

* Use dedicated, non-human service accounts for every distinct agent instance.
* Ensure agent service roles inherit access only to pre-aggregated analytical views rather than raw transactional data tables.
* Set execution timeouts on agent sessions to 10 seconds or less to stop resource exhaustion queries.
