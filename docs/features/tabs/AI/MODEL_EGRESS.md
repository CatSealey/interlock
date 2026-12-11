# Specification: Model Egress & Sensitivity Firewall

## Overview

When integrating platform data with external generative AI models (such as third-party APIs), organizations risk exposing confidential business records or regulated personal data. The Model Egress & Sensitivity Firewall acts as a data flow control plane, preventing unmasked sensitive records from reaching untrusted external model endpoints while permitting safe flows to internal platform models.

---

## Destination Classification Taxonomy

Models are classified into security zones:

1. **Zone 1: Platform Native Models (Internal)**
* Models executing within the protected enterprise data boundary (e.g., Snowflake Cortex, Databricks Mosaic AI).
* *Policy:* High-sensitivity data permitted subject to active masking rules.


2. **Zone 2: Approved Enterprise Third-Party SaaS (External)**
* External API models operating under enterprise privacy agreements (e.g., dedicated Azure OpenAI endpoints).
* *Policy:* Moderate-sensitivity data permitted with mandatory token redaction.


3. **Zone 3: Public / Unvetted Model Endpoints (External)**
* Public model endpoints, personal API keys, or web-based endpoints.
* *Policy:* **STRICT BLOCK** for any non-public data.



---

## Data Flow Matrix

| Source Table Data Tag | Native Platform Models (Zone 1) | Approved Enterprise SaaS (Zone 2) | Public / Unvetted APIs (Zone 3) |
| --- | --- | --- | --- |
| **PUBLIC** | 🟢 Allow Raw | 🟢 Allow Raw | 🟢 Allow Raw |
| **INTERNAL** | 🟢 Allow Raw | 🟡 Allow Redacted | 🔴 Block |
| **PII / PHI** | 🟡 Allow Redacted | 🔴 Block | 🔴 Block |
| **RESTRICTED / PCI** | 🔴 Block | 🔴 Block | 🔴 Block |

---

## Real-Time Redaction Pipeline

```text
[ Raw Database Record ]
       │
       ▼
[ Classification Scanner ] ──( Contains PII: SSN, Email )
       │
       ▼
[ Token Masking Engine ]
       │
       ├─► Replace SSN   --> "XXX-XX-XXXX"
       └─► Replace Email --> "[REDACTED_EMAIL]"
       │
       ▼
[ Sanitized Payload Sent to Model Endpoint ]

```

---

## Configuration & Management

1. Navigate to **AI Governance** $\rightarrow$ **Egress Firewall**.
2. Select target model endpoints to define their security classification zone.
3. Map data sensitivity tags (e.g., `CONFIDENTIAL`, `PII`) to destination policies.
4. Enable **Automatic Fallback Blocking** to terminate requests attempting to route tagged data to unclassified endpoints.

---

## Edge Cases

* **Custom External Functions:** If developers deploy custom SQL UDFs that wrap external API requests, InterLock inspects the UDF definition and binds it to the Egress Firewall policy rules.
* **Proxy Connectivity Outages:** If the sensitivity classification service experiences latency exceeding 200ms, the firewall defaults to a **fail-closed** state, blocking external model calls until health is restored.
