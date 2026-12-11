# Project Plan - Time, Cost and ROI

## Purpose

This document provides one consistent estimate for delivery time, project cost, and expected returns for the InterLock data governance and security product (Snowflake first, with Databricks and other platforms to follow).

It compares two delivery models using the same baseline assumptions:

- Manual delivery: developers work without AI coding assistance.
- AI-assisted delivery: developers use AI for scaffolding, test generation, documentation, SQL and template drafting, and UI iteration, with human review retained for architecture, security, and production release decisions.

## Key assumptions

- Loaded engineering cost per FTE-week:
	- Low: $1,850
	- High: $3,470
- Non-engineering program costs:
	- Infrastructure and monitoring: $6,000 to $35,000
	- Marketing and sales enablement: $20,000 to $80,000
	- Professional services and pilot support: $10,000 to $50,000
- AI-only overhead:
	- AI workflow setup and prompt engineering: $11,100 to $20,820
	- AI tooling and model spend: $5,000 to $40,000
- Contingency: 15% of subtotal
- Revenue assumptions for ROI:
	- Conservative ARR per paying customer: $30,000
	- Base ARR per paying customer: $60,000
	- Aggressive ARR per paying customer: $120,000
- Gross margin: 70%
- Customer lifetime used for ROI modelling: 3 years

## 0. At-a-glance comparison

| Measure | Manual estimate | AI-assisted estimate | Difference |
|---|---:|---:|---:|
| Delivery time | 27 weeks | 22 to 23 weeks | 4 to 5 weeks faster |
| Direct engineering effort | 58.5 FTE-weeks | 44.5 FTE-weeks | 24% lower |
| Total project cost - low case | $163,731 | $154,546 | $9,185 lower |
| Total project cost - high case | $419,204 | $437,191 | $17,987 higher |
| 3-year break-even in base ARR case | 2 to 4 customers | 2 to 4 customers | Similar, with faster delivery |

## 1. Delivery estimate - manual vs AI-assisted

The table below keeps both estimates in one place, but separates the manual and AI-assisted values into distinct columns.

| Phase | Primary owners | Manual - effort | Manual - duration | Manual - cost | AI-assisted - effort | AI-assisted - duration | AI-assisted - cost | AI impact |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Discovery and onboarding | PM, Security SME | 2.0 FTE-weeks | 2 weeks | $3,700 to $6,940 | 1.8 FTE-weeks | 2 weeks | $3,330 to $6,246 | Minimal compression; mostly planning and alignment |
| Connector and canonical data model | Backend | 12.0 FTE-weeks | 6 weeks | $22,200 to $41,640 | 9.0 FTE-weeks | 5 weeks | $16,650 to $31,230 | Faster drafting of connectors, schema mappings and tests |
| RBAC and SoD engine | Backend, Security SME | 15.0 FTE-weeks | 6 weeks | $27,750 to $52,050 | 12.0 FTE-weeks | 5 weeks | $22,200 to $41,640 | Moderate gain; design and validation still human-led |
| RLS auditing and governance templates | Backend, Security SME, Frontend | 8.0 FTE-weeks | 4 weeks | $14,800 to $27,760 | 6.0 FTE-weeks | 3 weeks | $11,100 to $20,820 | Good gain on pattern detection and template generation |
| UI and reporting | Frontend | 4.0 FTE-weeks | 4 weeks | $7,400 to $13,880 | 2.4 FTE-weeks | 3 weeks | $4,440 to $8,328 | Highest gain from component scaffolding and iteration |
| Integrations and monitoring | Backend, DevOps | 4.5 FTE-weeks | 3 weeks | $8,325 to $15,615 | 3.4 FTE-weeks | 2 to 3 weeks | $6,253 to $11,729 | Faster boilerplate for webhooks, metrics and alerts |
| QA, performance and security review | QA, Security SME | 3.0 FTE-weeks | 3 weeks | $5,550 to $10,410 | 2.4 FTE-weeks | 2 to 3 weeks | $4,440 to $8,328 | Smaller gain because verification work remains |
| Pilot execution and tuning | PM, Pilot owner, SME | 6.0 FTE-weeks | 4 weeks | $11,100 to $20,820 | 5.1 FTE-weeks | 4 weeks | $9,435 to $17,697 | Limited gain; customer coordination dominates |
| Production readiness and launch | DevOps, PM | 3.0 FTE-weeks | 3 weeks | $5,550 to $10,410 | 2.4 FTE-weeks | 3 weeks | $4,440 to $8,328 | Small gain on CI/CD templates and runbooks |
| Total direct engineering |  | 58.5 FTE-weeks | 27 weeks | $106,375 to $199,525 | 44.5 FTE-weeks | 22 to 23 weeks | $82,288 to $154,346 | Around 24% less effort and 4 to 5 weeks faster |

Notes:

- AI assistance reduces direct engineering effort by about 24%.
- Calendar time falls by less than effort because pilot work, approvals, and security validation do not compress at the same rate as coding tasks.
- The duration figures above are active phase windows, not strictly additive, because some phases overlap.

## 2. Total project cost - manual vs AI-assisted

This section uses one costing model only: bottom-up phase cost plus program costs. The earlier top-down personnel band has been removed from the total because it duplicates engineering labour already included above.

| Cost category | Manual - low | Manual - high | AI-assisted - low | AI-assisted - high | Separation note |
|---|---:|---:|---:|---:|---|
| Direct engineering | $106,375 | $199,525 | $82,288 | $154,346 | Lower under AI because effort reduces |
| AI workflow setup and prompt engineering | - | - | $11,100 | $20,820 | AI-only cost |
| AI tooling and model spend | - | - | $5,000 | $40,000 | AI-only cost |
| Infrastructure and monitoring | $6,000 | $35,000 | $6,000 | $35,000 | Same in both models |
| Marketing and sales enablement | $20,000 | $80,000 | $20,000 | $80,000 | Same in both models |
| Professional services and pilot support | $10,000 | $50,000 | $10,000 | $50,000 | Same in both models |
| Subtotal before contingency | $142,375 | $364,525 | $134,388 | $380,166 | AI is lower before tooling in the low case |
| Contingency at 15% | $21,356 | $54,679 | $20,158 | $57,025 | Follows subtotal |
| Estimated total project cost | $163,731 | $419,204 | $154,546 | $437,191 | AI is cheaper in the low case, slightly higher in the high case |

Interpretation:

- In the low-cost case, AI-assisted delivery is slightly cheaper and faster.
- In the high-cost case, AI-assisted delivery is still faster, but can become slightly more expensive if tooling and enablement spend are heavy.
- The practical conclusion is that AI is best justified on speed and throughput first, with cost savings as a possible but not guaranteed second benefit.

## 3. Pricing, support and maintenance economics

For this type of product, pricing should be anchored to governance risk reduction and audit time saved, not to generic per-seat SaaS benchmarks. In practice, that means annual contracts are a better commercial fit than low-cost monthly self-serve pricing.

Recommended pricing approach:

- Charge annually by default, while showing a monthly equivalent for budgeting.
- Charge onboarding or implementation services separately from the subscription.
- Keep support and maintenance inside the subscription for standard tiers, then charge extra for premium SLA or dedicated customer engineering.

### 3.1 Indicative subscription pricing

| Package | Typical scope | Indicative monthly price | Indicative annual price | Notes |
|---|---|---:|---:|---|
| Pilot / single-account | 1 platform account (Snowflake first), core RBAC and findings workflow, limited integrations | $2,500 to $3,500 | $30,000 to $42,000 | Good for first production customer or short buying cycle |
| Standard / production | 1 to 3 accounts, RBAC + SoD + RLS governance, exports, alerting, normal support | $4,500 to $7,000 | $54,000 to $84,000 | Most credible default commercial tier |
| Enterprise / multi-account | Multiple accounts or business units, advanced controls, premium SLA, integration support | $8,000 to $15,000 | $96,000 to $180,000 | Best fit where audit, compliance and admin effort are high |

Commercial recommendation:

- Use $5,000 per month, or $60,000 per year, as the working base-case price for ROI modelling.
- Use $2,500 per month, or $30,000 per year, as the conservative floor.
- Use $10,000 per month, or $120,000 per year, as the enterprise upside case.

### 3.2 Estimated monthly and annual support cost per customer

These figures represent the vendor-side recurring cost to maintain and support one customer once the product is live. They include shared engineering time, issue handling, patching, release management, customer support touch time, monitoring, and hosting/tooling allocation.

| Package | Estimated monthly support and maintenance cost | Estimated annual support and maintenance cost | Margin comment |
|---|---:|---:|---|
| Pilot / single-account | $700 to $1,200 | $8,400 to $14,400 | Healthy only if sold above $30k annually |
| Standard / production | $1,500 to $2,500 | $18,000 to $30,000 | Works well at $54k to $84k annual pricing |
| Enterprise / multi-account | $3,000 to $5,500 | $36,000 to $66,000 | Higher touch, but still strong margin at enterprise pricing |

### 3.3 Shared platform maintenance cost for the vendor

In addition to per-customer support cost, there is a fixed platform maintenance burden whether there is one customer or many.

| Cost area | Monthly cost | Annual cost | Assumption |
|---|---:|---:|---|
| Product maintenance engineering | $4,000 to $15,000 | $48,000 to $180,000 | Roughly 0.5 to 1.0 FTE for bug fixes, releases and security updates |
| Support and on-call coverage | $1,600 to $6,000 | $19,200 to $72,000 | Roughly 0.2 to 0.4 FTE shared across customers |
| Hosting, monitoring, backups and tooling | $300 to $1,600 | $3,600 to $19,200 | Based on lightweight containerised (SPCS) deployment plus monitoring/security tools |
| Total shared maintenance cost | $5,900 to $22,600 | $70,800 to $271,200 | Fixed operating cost before customer-specific effort |

### 3.4 Gross profit per customer at representative price points

| Scenario | Price per month | Price per year | Support cost per month | Support cost per year | Gross profit per year |
|---|---:|---:|---:|---:|---:|
| Conservative | $2,500 | $30,000 | $900 | $10,800 | $19,200 |
| Base | $5,000 | $60,000 | $1,600 | $19,200 | $40,800 |
| Enterprise | $10,000 | $120,000 | $3,000 | $36,000 | $84,000 |

Interpretation:

- The current ROI model becomes easier to reason about if the base case is treated as a $5,000 per month, or $60,000 per year, product.
- At that price, each steady-state customer contributes about $40,800 per year before sales and overhead.
- At the enterprise price point, one customer can contribute about $84,000 per year before sales and overhead.

### 3.5 Customers needed to cover annual maintenance

This is separate from recovering the original build cost. It answers the simpler question: how many paying customers are needed just to cover one year of ongoing maintenance and support?

| Scenario | Gross profit per customer per year | Customers needed to cover low annual maintenance | Customers needed to cover high annual maintenance |
|---|---:|---:|---:|
| Conservative | $19,200 | 4 | 15 |
| Base | $40,800 | 2 | 7 |
| Enterprise | $84,000 | 1 | 4 |

### 3.6 Customers needed to recover build cost plus first-year maintenance

This combines the upfront product build with one year of shared maintenance.

| Delivery model | Low-cost case customers needed at $60k annual price | High-cost case customers needed at $60k annual price |
|---|---:|---:|
| Manual build | 6 | 17 |
| AI-assisted build | 6 | 18 |

Interpretation:

- If you price the product around $60k per year, the commercial viability becomes credible once you can see a path to roughly 6 customers in a favorable delivery and operating case.
- If the build runs expensive and operations are high touch, you need closer to 17 to 18 customers to recover the initial investment plus the first year of support.
- That is why enterprise pricing discipline matters more than small efficiency gains in development.

## 4. ROI and returns

For build approval, the most useful view is project-level return, not just LTV to CAC.

Project return formula:

ROI = ((number of paying customers x ARR x gross margin x 3 years) - project cost) / project cost

### 4.1 Three-year gross profit per customer

| Scenario | ARR per customer | Gross margin | Lifetime | 3-year gross profit per customer |
|---|---:|---:|---:|---:|
| Conservative | $30,000 | 70% | 3 years | $63,000 |
| Base | $60,000 | 70% | 3 years | $126,000 |
| Aggressive | $120,000 | 70% | 3 years | $252,000 |

### 4.2 Customers needed to recover project investment over 3 years

| Scenario | Manual build | AI-assisted build |
|---|---:|---:|
| Conservative | 3 to 7 customers | 3 to 7 customers |
| Base | 2 to 4 customers | 2 to 4 customers |
| Aggressive | 1 to 2 customers | 1 to 2 customers |

### 4.3 Customers needed to recover project investment within 12 months of go-live

This uses first-year gross profit only.

| Scenario | First-year gross profit per customer | Manual build | AI-assisted build |
|---|---:|---:|---:|
| Conservative | $21,000 | 8 to 20 customers | 8 to 21 customers |
| Base | $42,000 | 4 to 10 customers | 4 to 11 customers |
| Aggressive | $84,000 | 2 to 5 customers | 2 to 6 customers |

### 4.4 Example ROI at 5 paying customers over 3 years

| Scenario | 5-customer 3-year gross profit | Manual ROI | AI-assisted ROI |
|---|---:|---:|---:|
| Conservative | $315,000 | -25% to 92% | -28% to 104% |
| Base | $630,000 | 50% to 285% | 44% to 308% |
| Aggressive | $1,260,000 | 201% to 669% | 188% to 715% |

## 5. Recommendation

- Use the manual estimate as the baseline approval number if leadership wants the simplest and most conservative cost case.
- Use the AI-assisted estimate if speed to pilot matters and the team already has clear controls for code review, testing, and security validation.
- Use $5,000 per month, or $60,000 per year, as the default pricing assumption until pilot evidence supports pushing the product higher.
- Assume shared platform maintenance of roughly $71k to $271k per year, plus customer-specific support cost of roughly $19k per year for a standard customer.
- For director-level approval, the most credible planning assumption is:
	- Delivery time: 27 weeks manual, 22 to 23 weeks AI-assisted
	- Total project cost: $164k to $419k manual, $155k to $437k AI-assisted
	- Base commercial model: $5k/month or $60k/year subscription
	- Ongoing support cost: about $1.6k/month or $19.2k/year per standard customer
	- Break-even target: 2 to 4 paying customers over 3 years in the base ARR scenario, or about 6 customers to recover build cost plus first-year maintenance in the favorable case
