# InterLock — Marketing & Sales Strategy

**Purpose:** A go-to-market playbook for sales teams, marketing leaders, and business development. Covers positioning, buyer personas, messaging strategy, pricing, sales motion, and differentiation.

**Version:** 2.0 | July 2026

---

## 1. The Problem We Solve

Modern enterprises running Snowflake face three critical governance failures:

1. **Role allocation is invisible and unowned.** Access is the product of hundreds of accumulated roles, grants, and future grants—but no native console answers auditors' core questions: *who can effectively reach this data, through which inheritance chain, and who approved it?*

2. **Drift is the default state.** The role hierarchy that was designed is never the role hierarchy running. Emergency grants, departed engineers' bespoke access, and manual hotfixes accumulate silently. Teams either tolerate dangerous drift or periodically brute-force redeploy everything—both unacceptable.

3. **Audit transparency is reconstructed, not recorded.** When an audit lands, evidence of who had access, when it changed, and why must be assembled retroactively from query history and email threads—weeks of senior engineering time per cycle.

**InterLock's thesis:** These three failures share one root cause—governance state lives only *implicitly* inside the platform (Snowflake first)—and one fix: an explicit, versioned, auditable control layer that the platform is continuously reconciled against.

---

## 2. Positioning & Messaging

### Brand Promise

**"Governance that turns invisible access into actionable control."**

InterLock is the data-tier governance control plane for cloud data platforms (Snowflake first, Databricks and others planned)—centralising role design, access audits, drift detection, and remediation in one application backed by a tamper-proof audit trail. It makes governance visible, auditable, and automated.

### Core Elevator Pitch (60 seconds)

*InterLock gives data-platform teams (Snowflake first) what their platform can't: a control-plane view of who can reach what data, why, and what's changed. In one first scan, customers find dormant credentials, overprivileged roles, and governance debt they didn't know they had. Then they remediate it—with approval workflows, hard expiry on break-glass access, and a hash-chained audit trail that auditors can verify without touching query history.*

### Key Value Drivers

- **Risk Reduction:** Dormant credentials, ACCOUNTADMIN sprawl, and role drift surface in one scan
- **Audit Evidence:** A tamper-proof, hash-chained audit trail that survives compliance interrogation
- **Remediation Automation:** One-click reconciliation, scheduled dormancy sweeps, policy-driven auto-revocation
- **Compliance Posture:** Role templates for Healthcare/HIPAA, Finance/SOX, Government, and Manufacturing—audit-ready out of the box
- **Operational Efficiency:** 50% reduction in governance administration time vs. manual processes

---

## 3. Buyer Personas & Messaging

### Persona 1: The CISO – Sell Risk Reduction & Defensible Evidence

**Buying motivation:** Attack-surface reduction, audit defence, compliance scorecard.

**Pain points:**
- Can't answer the auditor's question: *who has what access, and why?*
- Dormant credentials and ACCOUNTADMIN sprawl are live security risks
- Manual access reviews are expensive and error-prone
- Compliance cycles burn weeks of senior engineering time

**Messaging hook:**

*"You have dormant credentials, ACCOUNTADMIN sprawl, and role drift in your Snowflake account right now—and no tool on your stack can see below the login. IAM tools stop at authentication. InterLock governs what identities can **reach inside** the warehouse."*

**Demo talking point:**

*"In your first health scan, we'll show you: dormant users with live credentials, schemas whose new objects default to public, admin counts over policy. Each finding is screenshot-ready for your board. Then we show the remediation: break-glass access that expires itself, drift that reconciles continuously instead of annually, and a hash-chained audit trail your auditors can verify rather than trust."*

**Business case language:**

- Measurable attack-surface reduction
- Audit preparation measured in hours of export, not weeks of archaeology
- Compliance KPI: health score, trending, exportable for board reporting

---

### Persona 2: The CDO (Chief Data Officer) – Sell Governance Velocity & Enablement

**Buying motivation:** Governance velocity, data democratisation, compliance as product feature (not speed bump).

**Pain points:**
- Governance backlog is rationing data strategy—every role request, access review, and offboarding is manual DBA work
- Can't democratise data access without compliance risk; too risky to self-serve
- Quarterly access reviews are labour-intensive and late
- Compliance requirements slow down the data business

**Messaging hook:**

*"Your governance backlog is rationing your data strategy. Every role request, access review, and offboarding your platform team hand-crafts is analytics your business isn't doing. InterLock templates the role architecture, automates joiner-mover-leaver mechanics, and gives data owners self-service visibility into who can reach their data—so you can democratise safely."*

**Demo talking point:**

*"In one action, deploy a complete base + sector role architecture (Healthcare, Finance, Government, Manufacturing). Offboarding is automatic: grace periods, scheduled revoke, zero manual overhead. Data owners see exactly who can reach their data without filing a ticket. Auditors see compliance coverage and trending."*

**Business case language:**

- 50% reduction in governance administration time
- Audit preparation measured in hours, not weeks
- Time-to-access measured in hours, not weeks
- Governance as a shipped feature of the data platform, not a consulting engagement

---

### Persona 3: The Platform Engineer / Snowflake Admin

**Buying motivation:** Operational efficiency, automation, visibility.

**Pain points:**
- Role hierarchy is opaque; inheritance chains are invisible
- Manual access reviews and drift cleanup consume 20–30% of time
- SoD rules are in spreadsheets; violations go undetected
- Offboarding is error-prone; orphaned roles accumulate

**Messaging hook:**

*"You know your role hierarchy is drifting. You don't have a fast way to see it or fix it. InterLock gives you a visual role graph, drift detection with compliance scoring, and one-click remediation—so you can spend your time on strategy, not spreadsheets."*

---

### Persona 4: The Compliance Officer / Internal Auditor

**Buying motivation:** Evidence, audit readiness, continuous monitoring.

**Pain points:**
- Access evidence is assembled retroactively from query history and email
- No single source of truth for governance decisions
- Quarterly access reviews are time-consuming and incomplete
- SoD violations are found after-the-fact, not prevented

**Messaging hook:**

*"InterLock's audit trail is evidentiary infrastructure—hash-chained, append-only, with before-state and after-state captures. You can answer 'who had this access on this date?' without reconstruction. Every governance decision is permanently evidenced."*

---

## 4. Sales Enablement Pack

### Materials Currently Available

- **Project Blueprint** – 10-section strategic document with architecture, feature set, and roadmap
- **Engineering Gap Analysis** – Companion technical document for security reviewers and technical due diligence

### Materials to Build

**High priority (required for first pilot):**
- [ ] Executive one-pager (1 page, CISO messaging + business case)
- [ ] Sales deck (12–15 slides: problem, solution, proof, pricing, roadmap)
- [ ] Pilot offer sheet (scope, timeline, deliverables, success metrics, conversion price)
- [ ] ROI calculator (inputs: role count, audit hours, admin hours → outputs: savings, payback period)

**Medium priority (needed before Series A):**
- [ ] Technical integration guide (minimum permissions, deployment paths, API/CLI reference)
- [ ] Security FAQ (secrets management, audit trail design, data residency, compliance frameworks)
- [ ] Competitor comparison (vs. Immuta, Privacera, Satori, Pathlock)

**Lower priority (for scale):**
- [ ] Industry-specific case studies (Healthcare/HIPAA, Finance/SOX, Government)
- [ ] Procurement FAQ (SLAs, support model, data handling, update cadence)
- [ ] Video demo (3 min: health scan, findings, remediation, audit trail)

---

## 5. Recommended Pricing Direction

All figures in USD with GBP equivalents (1 USD = 0.79 GBP).

### Commercial Tiers

| Tier | Annual Cost | Use Case |
|---|---|---|
| **Pilot / Proof of Concept** | $30k–42k (£23.6k–33.1k) | 1–3 week scoped pilot; single Snowflake account; exit artifact is quantified findings report |
| **Standard Production** | $54k–84k (£42.5k–66.1k) | Single-account production deployment; includes role templates, drift reporting, limited automation |
| **Enterprise** | $96k–180k (£75.6k–141.7k) | Multi-account deployments; full automation (auto-revoke, scheduled sweeps); dedicated support; SoD rule pack customisation |

### Financial Metrics

- **Working base case:** $60k (£47.2k) ARR per customer
- **Gross margin:** ~70%
- **Support cost:** ~$19.2k (£15.2k) annually per standard customer
- **Build investment:** $155k–437k (£122k–344k) over 22–27 weeks
- **Break-even:** 2–4 customers on 3-year recovery at base ARR

### Pricing Rationale

- **Pilot tier** converts on quantified findings (dormant credentials, warehouse savings, admin-hour baseline)
- **Standard tier** captures teams ready for continuous governance (reconciliation, health checks, templates)
- **Enterprise tier** commands premium for multi-account routing, SoD customisation, and automation at scale

### Commercial Methodology

The financial metrics above reflect the following methodology:

**Pricing strategy:** Tiers are anchored to governance risk reduction and audit time saved, not generic per-seat SaaS benchmarks. Pilot suits early production customers; Standard covers most enterprises; Enterprise addresses multi-account or high-compliance buyers.

**Build investment basis:** Calculated from FTE-week engineering costs (£1,460–£2,742) across 9 delivery phases (discovery, connectors, RBAC/SoD engine, RLS templates, UI, integrations, QA, pilot, production readiness), plus infrastructure (£4.7k–£27.7k), marketing/sales enablement (£15.8k–£63.2k), and professional services (£7.9k–£39.5k). Manual delivery is baseline; AI-assisted reduces engineering effort by ~24% and compresses timeline by 4–5 weeks, though tooling costs (£3.9k–£31.6k) can offset labour savings in high-cost scenarios.

**Break-even and ROI framework:** Uses base case of £47.2k ARR per customer with 70% gross margin. ROI formula: (customers × ARR × margin × 3 years) minus build cost, divided by build cost. At 2–4 customers over 3 years, the project reaches break-even; at 5 customers, gross profit of £497.4k yields 44%–308% ROI depending on delivery cost case. Support cost of £15.2k annually per standard customer is scalable; fixed platform maintenance (£55.9k–£214.2k per year) covers product engineering, on-call, and hosting across all customers.

---

## 6. Sales Motion

### Recommended Play: Pilot → Proof → Production

**Stage 1: Land (4–8 weeks)**
- Engage CISO or CDO as primary sponsor
- Scope a focused pilot: single Snowflake account, defined scope, 1–3 weeks
- Deliver a quantified findings report: dormant users, role violations, estimated warehouse savings, admin-hour baseline
- Pilot cost: $30k–42k (£23.6k–33.1k)

**Stage 2: Proof (2–4 weeks)**
- Sponsor reviews findings with board/leadership
- Engineering/security team evaluates proof of concept
- Define remediation roadmap

**Stage 3: Convert (4–8 weeks)**
- Convert to Standard or Enterprise annual subscription
- Standard: $54k–84k (£42.5k–66.1k) annually
- Enterprise: $96k–180k (£75.6k–141.7k) annually with multi-account expansion

**Expected sales cycle:** 60–120 days for serious enterprise buyer

### Key Selling Points by Stage

**Pilot conversations:**
- "We'll scan your account and give you a findings report in 1–3 weeks"
- "You'll see dormant credentials, overprivileged roles, and estimated savings"
- "No long commitment—just pay for the pilot and make a decision from real data"

**Production conversations:**
- "Drift detection runs continuously; remediation is one-click"
- "Offboarding is automatic; role expiry revokes without human action"
- "Your auditors get an audit trail they can trust"

---

## 7. Competitor Positioning

### Direct Competitors

**Immuta**
- Focus: Policy-based data access governance across platforms
- Strength: Multi-platform support; policy engine
- Weakness: Complex implementation; not Snowflake-native workflow
- vs. InterLock: We're lighter, pilot-first, and Snowflake-focused; they're enterprise platforms

**Privacera**
- Focus: Enterprise data access governance and enforcement
- Strength: Broad platform coverage; enterprise sales motion
- Weakness: Heavy implementation lift; DSPM positioning clouds governance message
- vs. InterLock: We're faster to pilot and value; they're enterprise bundles

**Satori**
- Focus: Data security with emphasis on sensitive-data access control
- Strength: Fast deployment; strong security motion
- Weakness: Not primarily a governance/RBAC tool
- vs. InterLock: They protect columns; we control roles and remediate drift at scale

### Adjacent Competitors

**SailPoint / Saviynt (Identity Governance)**
- Stop at authentication—don't model warehouse-level access
- vs. InterLock: We govern **inside** the data platform, not at the login layer

**BigID (Data Security Platform)**
- Broad discovery and classification; access intelligence is secondary
- vs. InterLock: We're focused and opinionated; they're a broad platform

### Competitive Differentiation

| Dimension | InterLock | Immuta | Privacera | Satori |
|---|---|---|---|---|
| **Snowflake-native governance** | ✓ | ◐ | ◐ | ◐ |
| **RBAC + SoD + RLS in one plane** | ✓ | ◐ | ◐ | ◐ |
| **Audit trail (hash-chained, tamper-proof)** | ✓ | ✗ | ✗ | ✗ |
| **Drift detection + remediation** | ✓ | ◐ | ◐ | ✗ |
| **Lightweight pilot motion** | ✓ | ✗ | ✗ | ✓ |
| **Role templates (by sector)** | ✓ | ◐ | ◐ | ✗ |
| **Native App deployment (no secrets)** | ✓ | ✗ | ✗ | ✗ |

---

## 8. Pricing Objection Handlers

### "That's expensive for a pilot."

*"$30k–42k (£23.6k–33.1k) for 1–3 weeks covers a complete health scan of your account. In that scan, you'll identify: dormant credentials (security risk + licence savings), ACCOUNTADMIN sprawl, role drift, and SoD violations. The findings report alone typically pays for the pilot in avoided breach risk or reclaimed licences. And if you don't find value, you don't renew—it's a no-lock pilot."*

### "We're already using identity governance tool X."

*"Your identity tool governs who logs in. InterLock governs what they can do **inside** Snowflake once they're authenticated. They're orthogonal—your IdP + InterLock together give you login + data-tier control."*

### "Can't we just use Snowflake's native RBAC console?"

*"Snowflake's console shows you what's configured, but not what's actually reachable. Role inheritance can be 5–10 levels deep—a user can inherit privileges they don't directly hold. InterLock computes reachability (via graph traversal), detects SoD violations in the transitive closure, and shows you the exact grant chain that created a risk. That's not visible in the native console."*

### "We'll handle this in-house with scripts."

*"Role governance scripts can work short-term, but they don't scale: manual reviews fail on transitive inheritance, audit trails are recreated retroactively, and there's no drift detection. When your account grows to 100+ roles or you get audited, you'll wish you had a system. InterLock amortises the cost across multiple customers."*

---

## 9. Commercial Risks

### Risk 1: Positioning Creep
**Risk:** The product is positioned as a broad DSPM or IAM replacement instead of a focused governance control-plane.
**Mitigation:** 
- Marketing materials always lead with "Snowflake governance" not "data security platform"
- Competitive comparisons are explicit: "We govern Snowflake access, not enterprise identities"
- Sales guidance caps scope to RBAC, SoD, RLS, and audit trails—not network policies, secrets scanning, or identity federation

### Risk 2: Maturity Oversell
**Risk:** Prototype capabilities are presented as production-ready; roadmap claims are mixed with current-state claims.
**Mitigation:**
- All demos use labelled data, not customer accounts, until production hardening is complete
- Pilot offers explicitly state: "This is a supervised pilot; full automation roadmap starts after pilot close"
- Sales deck has a dedicated "Current State vs. Roadmap" slide; current-state is conservative, roadmap is aspirational

### Risk 3: Pricing Discipline Slips
**Risk:** Pilots are sold as cheap consulting; annual contract discipline erodes.
**Mitigation:**
- Pilot offers have hard scope and exit criteria (quantified findings report + go/no-go decision)
- Conversion targets are preset: "Pilot $30k–42k (£23.6k–33.1k); convert to Standard $54k–84k (£42.5k–66.1k) or expand to Enterprise"
- No multi-month "extended pilots"—clear timeline and decision gate

### Risk 4: Buyer Confusion (CISO vs. CDO messaging)
**Risk:** The same pitch is used for both CISO and CDO buyers, hitting neither's priorities.
**Mitigation:**
- Sales team has explicit personas and messaging branching in playbooks
- Early discovery questions uncover buyer: "Is this a security/audit initiative or a data-operations initiative?"
- Deck has separate flows (risk + evidence for CISO; velocity + enablement for CDO)

---

## 10. Sales Conversation Starters

### Cold/Warm Outreach Template

**Subject:** *Snowflake governance in one health scan*

Body:

*Hi [Name],*

*Most Snowflake accounts we talk to have accumulated role drift they can't see—dormant credentials, emergency grants that became permanent, SoD violations buried in inheritance chains. One customer found 47 dormant users with live credentials in their first scan.*

*We run a scoped 1–3 week pilot with quantified findings: role violations, dormant-credential count, estimated governance savings, and an audit-ready remediation roadmap.*

*Interested in exploring whether InterLock fits your account?*

*[Link to pilot offer sheet]*

---

### Discovery Call Questions (First 15 minutes)

1. "Walk me through your current Snowflake governance process—how do you manage role lifecycle and access reviews?"
2. "What's your biggest pain point: discovering risks, remediating them, or proving compliance?"
3. "When was your last access review? How long did it take?"
4. "Do you have SoD rules defined? How are violations detected?"
5. "Who would own a governance control-plane tool at your org—security, data platform, or audit?"

---

### Pilot Close Template

*"Here's what the pilot delivers:*
- *A health scan of your Snowflake account*
- *Quantified findings: dormant users, role violations, estimated savings*
- *A remediation roadmap*
- *A go/no-go decision on moving to production*

*Timeline: 1–3 weeks. Cost: $30k–42k (£23.6k–33.1k). If you see value and want to continue, we move to Standard ($54k–84k / £42.5k–66.1k annually) or Enterprise."*

---

## 11. Brand Identity & Marketing Assets

### 11.1 Logo & Visual Identity

InterLock's brand identity is built on a distinctive shield logo that communicates security, trust, and governance at a glance.

![InterLock Brand Identity Guide](InterLock-Design.png)

**Logo Variations:**
- **Core Shield Logo** – Vertical format, used for primary branding and app interfaces
- **Horizontal Logo Variation** – Landscape format for headers, banners, and presentations

**Color Palette:**
- **Azure Teal (#2792a1)** – Primary brand colour, conveys trust and security
- **Orange (#e0893d)** – Accent colour for highlights and calls-to-action
- **Azure Dark (#145a8e)** – Secondary colour for depth and contrast
- **Azure Medium (#1f7b99)** – Supporting colour for UI elements
- **Light Azure (#a9e0f5)** – Light accent for callout boxes and supporting elements

**Typography:**
- **Montserrat** – Primary font family for all text; clean, modern, highly legible across print and digital

### 11.2 Marketing Style Guide

The brand identity extends across multiple touchpoints:

**Print Materials:**
- Brochure covers with integrated shield and colour patterns
- Business cards and collateral with consistent colour blocking

**Digital & Events:**
- Conference roll-up banners with vertical shield and key messaging
- App landing pages with hero section and integrated logo
- Social media templates (Instagram squares, LinkedIn headers) with branded layouts

**Branded Merchandise:**
- Apparel (polo shirts, hoodies) with embroidered shield
- Promotional items (branded bags, mugs, notebooks)
- All merchandise uses consistent colour palette and typography

### 11.3 Asset Management

**Current assets available:**
- [ ] Primary logo files (EPS, PNG, SVG)
- [ ] Social media templates (1200×1200 for Instagram, 1500×500 for LinkedIn)
- [ ] PowerPoint template with branded master slides
- [ ] Email signature template
- [ ] Pitch deck template (12–15 slides)
- [ ] One-page brochure template
- [ ] Case study template

**Assets to create:**
- [ ] Conference booth graphics (6ft banner, table skirt, backlit display)
- [ ] Promotional video bumper (3–5 seconds with logo reveal)
- [ ] Merchandise mockups for partner/customer giveaways
- [ ] Animated social media content (LinkedIn posts, Instagram Reels, TikTok)
- [ ] Podcast cover art (if pursuing thought leadership channel)

### 11.4 Brand Usage Guidelines

**Do's:**
- Use the shield logo on all external communications
- Maintain consistent colour palette across all materials
- Use Montserrat font for all body text and headings
- Ensure minimum 1-inch clearance around the shield logo
- Pair the logo with the tagline: **"Governance that turns invisible access into actionable control"**

**Don'ts:**
- Never stretch or distort the shield logo
- Don't use unapproved colour variations
- Never place the logo on busy backgrounds without adequate contrast
- Don't mix fonts—Montserrat only for InterLock materials
- Don't remove the "InterLock" wordmark from the shield

---

## 12. Next Steps

**For Sales Team:**
- [ ] Internalise the three buyer personas and their pain points
- [ ] Practice the CISO vs. CDO messaging branching
- [ ] Use the cold-outreach template and discovery questions in 5 conversations; get feedback
- [ ] Flag any positioning objections or competitor questions for marketing review

**For Marketing Team:**
- [ ] Build the high-priority sales enablement pack (executive one-pager, deck, pilot sheet, ROI calculator)
- [ ] Create a one-page CISO positioning summary and one-page CDO positioning summary
- [ ] Develop three case-study outlines (Healthcare, Finance, Platform Engineering)
- [ ] Build a competitor comparison sheet with public-source evidence

**For Product/Leadership:**
- [ ] Confirm pricing tiers and margins with finance
- [ ] Validate pilot scope and 1–3 week timeline with engineering (is it feasible?)
- [ ] Confirm which automation features are production-ready vs. roadmap
- [ ] Define SLA commitments for Standard and Enterprise tiers before first paid customer

**For Brand & Creative:**
- [ ] Distribute InterLock brand guidelines to all teams (logo, colours, fonts, usage rules)
- [ ] Create PowerPoint template with branded master slides for sales presentations
- [ ] Build social media templates (Instagram, LinkedIn, Twitter) with brand identity
- [ ] Commission merchandise designs (polo shirts, bags, notebooks) for customer/partner programmes
- [ ] Create email signature templates for all team members
