# Specification: Prompt Redaction & RAG Audit Workbench

## Overview

Proving AI safety compliance requires complete visibility into the lifecycle of an AI request. The Prompt Redaction & RAG Audit Workbench provides a centralized, immutable audit log that links the requesting user identity, prompt text, applied redaction operations, retrieved vector source rows, and final model output.

---

## Audit Capture Architecture

For every AI request, the platform records a structured audit event containing five core dimensions:

```text
+---------------------------------------------------------------------------------------------------+
| AUDIT RECORD DIMENSIONS                                                                           |
| 1. ACTOR CONTEXT     : User ID, Role, IP Address, Session ID                                      |
| 2. PROMPT METADATA   : Raw Input, Redacted Tokens, System Message                                 |
| 3. RETRIEVAL CONTEXT : Vector Index Used, Source Table Row IDs, Similarity Scores                 |
| 4. MODEL EXECUTION   : Destination Model, Token Count, Latency                                    |
| 5. MODEL RESPONSE    : Generated Response Payload, Output Inspection Status                       |
+---------------------------------------------------------------------------------------------------+

```

---

## Workbench UI Layout

The audit workbench interface provides real-time streaming inspection and filtering tools for security operations teams:

```text
+---------------------------------------------------------------------------------------------------+
| AI PROMPT & RAG AUDIT INSPECTION CENTER                                                           |
| Search Actor/Model: [ AGENT_SUPPORT_USER v ] Filter Tag: [ PII_REDACTED v ] Time: [ Last 24h v ]  |
+---------------------------------------------------------------------------------------------------+
| EVENT STREAM                                                                                      |
| Timestamp           | Actor          | Target Model      | Source Rows | Redactions | Status    |
| --------------------+----------------+-------------------+-------------+------------+---------- |
| 2026-08-27 10:18:02 | `J_SMITH_HR`   | `CORTEX_LLAMA_3`  | 4 Rows      | 2 Tokens   | 🟢 PASSED |
| 2026-08-27 10:16:44 | `AGENT_MIGRATE`| `OPENAI_GPT4O`    | 0 Rows      | 0 Tokens   | 🔴 BLOCKED|
+---------------------------------------------------------------------------------------------------+
| AUDIT DETAIL DRAWER (Selected Event: 2026-08-27 10:18:02)                                         |
| Actor: `J_SMITH_HR` (Role: `HR_ANALYST`)                                                          |
| Model: `SNOWFLAKE.CORTEX.LLAMA_3_70B`                                                             |
|                                                                                                   |
| Original Prompt  : "Summarize performance feedback for John Doe (SSN: 000-12-3456)."             |
| Sanitized Prompt : "Summarize performance feedback for John Doe (SSN: [REDACTED_SSN])."           |
|                                                                                                   |
| RAG Source Rows Retrieved:                                                                        |
|  - `PROD_DB.HR.REVIEWS` -> Row ID `#88412` (Similarity: 0.92)                                      |
|  - `PROD_DB.HR.REVIEWS` -> Row ID `#88415` (Similarity: 0.88)                                      |
+---------------------------------------------------------------------------------------------------+

```

---

## Schema & Export Specifications

### Audit Record JSON Payload

```json
{
  "audit_event_id": "evt_99281140-6211-4b1a",
  "timestamp": "2026-08-27T10:18:02Z",
  "actor": {
    "user_id": "J_SMITH_HR",
    "role": "HR_ANALYST",
    "client_ip": "192.168.1.104"
  },
  "execution_details": {
    "model_endpoint": "SNOWFLAKE.CORTEX.LLAMA_3_70B",
    "zone_classification": "ZONE_1_NATIVE",
    "prompt_tokens": 142,
    "completion_tokens": 68
  },
  "sanitization": {
    "redaction_applied": true,
    "redacted_fields": ["SSN"]
  },
  "rag_retrieval": {
    "vector_index": "HR_REVIEW_SEARCH_IDX",
    "source_table": "PROD_DB.HR.REVIEWS",
    "retrieved_row_ids": ["88412", "88415"]
  }
}

```

---

## Compliance & Retention

* **Immutable Storage:** Audit records are written to write-once-read-many (WORM) storage tables (`GOVERNANCE_AUDIT_LOG_AI`) protected against alteration or deletion.
* **Export Formats:** Supports automated daily exports in JSON, Parquet, or CSV formats for SIEM ingestion (Splunk, Datadog, Microsoft Sentinel).
* **Compliance Reporting:** Pre-configured compliance reports cover SOC 2 Type II, HIPAA AI Access Controls, and EU AI Act Transparency Requirements.
