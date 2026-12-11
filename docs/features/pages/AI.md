# AI Governance & Data Flow Orchestration

## Overview

AI Governance & Data Flow Orchestration provides end-to-end access control, data egress prevention, and auditability across enterprise AI integrations, vector embeddings, and large language model (LLM) services. Rather than treating AI infrastructure as an isolated stack, this control plane bridges database-level security policies—such as Row-Level Security (RLS) and Column-Level Security (CLS)—directly into vector search indexes, autonomous Text-to-SQL agents, and third-party model endpoints.

---

## Purpose & Use Cases

**When to use AI Governance:**

* Extending existing database RLS/CLS policies to Retrieval-Augmented Generation (RAG) vector search indexes
* Containing autonomous Text-to-SQL agents operating under service accounts to prevent privilege escalation
* Preventing sensitive business data (PII, PHI, financial records) from leaking to external SaaS model providers
* Auditing prompt contexts, generated queries, and underlying table rows retrieved by LLM requests

**AI Governance Components:**

* **Vector Access Policy:** Rules ensuring vector search results honor source table RLS/CLS predicates
* **Agent Sandbox Boundary:** Strict execution constraints restricting LLMs to read-only, non-destructive SQL scopes
* **Model Egress Matrix:** Classification engine governing data movement between internal platform models and external APIs
* **RAG Audit Logger:** Immutable ledger capturing prompt inputs, redacted tokens, and source rows retrieved

---

## How AI Governance Works

When a user or AI agent interacts with database-backed AI services:

1. **Query & Retrieval Phase:** InterLock intercepts vector similarity queries and injects source table RLS filters into vector store metadata filters.
2. **Sanitization Phase:** Prompt inputs and retrieved context undergo real-time sensitivity scans; restricted columns are masked before model ingestion.
3. **Execution Guardrail Phase:** Text-to-SQL output is evaluated by an Abstract Syntax Tree (AST) parser to block unauthorized DDL/DML, multi-schema joins, or unindexed full scans.
4. **Audit Logging Phase:** Prompt context, sanitized tokens, model responses, and source row IDs are recorded in the central compliance repository.

---

## Core Security Pillars

### Pillar 1: Vector Search RLS/CLS Synchronization

Ensures that vector embeddings stored in platform indexes (e.g., Snowflake Cortex Search, Databricks Vector Search) do not expose rows or columns that the querying user lacks permissions to view.

### Pillar 2: Agent Scope & Injection Interception

Restricts Text-to-SQL agents and autonomous LLM workflows to bounded environments, enforcing statement type restrictions, query execution timeouts, and automatic result row caps.

### Pillar 3: Data Sensitivity & Model Egress Control

Categorizes model endpoints into platform-native vs. external SaaS models, applying dynamic masking or hard blocking rules based on table data classification tags.

### Pillar 4: Prompt Context Auditability

Tracks every interaction between database assets and LLMs to provide compliance teams with full traceability of what data was fed into model contexts.

---

## Best Practices

1. **Mirror Database RLS in Vector Stores:** Never deploy vector search indexes without binding source table access policies.
2. **Apply Default-Deny to External Models:** Block egress to external third-party LLM APIs for any table tagged with high sensitivity.
3. **Restrict Agent Service Accounts:** Assign dedicated, low-privilege database roles to AI service accounts rather than reusing administrative roles.
4. **Enforce Static Query Limits:** Always cap query result sets returned to LLMs to prevent token exhaustion and massive data extraction.
5. **Continuous Audit Monitoring:** Review agent execution logs weekly to identify prompt injection attempts or anomalous query generation.

---

## Related Features

* **Row-Level Security (RLS):** Defines the row filtering logic propagated into vector stores
* **Column-Level Security (CLS) & Masking:** Sanitizes sensitive text before embedding generation
* **Auto-Revoke & Guardrails:** Automatically isolates AI service roles exhibiting unexpected behavior
* **Reconciliation & Drift Detection:** Scans vector indexes and model privileges for policy bypasses
