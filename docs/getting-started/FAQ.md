# Frequently Asked Questions (FAQ)

## General Questions

### What's the difference between InterLock and just using Snowflake directly?

**Snowflake alone**: You write SQL to create roles, grant permissions, manage users. You manually track who has what access. Audits require manual investigation.

**InterLock**: You use a UI to manage governance workflows. No SQL required. Automatic audit logging. Visual hierarchy. Built-in compliance checks (SoD, drift detection, etc.).

**Analogy**: Snowflake is like a database server. InterLock is like a user-friendly admin tool that sits on top and makes governance easier.

---

### Do I need SQL knowledge to use InterLock?

**No.** Everything is UI-driven. If you can click buttons and fill out forms, you can use InterLock.

Behind the scenes, InterLock generates SQL, but you never need to write or see it (unless you want to).

---

### Is this a replacement for Snowflake's built-in RBAC?

**No, it's a management layer on top.**

Snowflake still handles the actual access control (roles, grants, permissions). InterLock helps you:
- Plan role structures
- Apply them consistently
- Track changes
- Detect problems
- Audit compliance

Think of it like this: Snowflake is the engine, InterLock is the dashboard.

---

### Can I use InterLock with my existing Snowflake roles?

**Yes.** InterLock can:
- Read your existing role structure (coming soon with Snowflake connector)
- Help you consolidate/reorganize roles
- Manage changes going forward
- Migrate to a new structure gradually

You don't need to start from scratch.

---

### Does InterLock replace my identity provider (Okta, Azure AD, etc.)?

**No.** InterLock works alongside your IdP.

- **IdP** handles: User creation, authentication, group membership
- **InterLock** handles: Who gets which Snowflake roles based on those groups/teams

Example: Okta syncs "engineering-team" group → InterLock assigns "data_analyst" role to all members.

---

## Features & Capabilities

### Can I undo an action?

**Not via the UI yet.** Actions are:
- Logged to the audit trail (you can see what was done)
- But not reversible through the UI

**Workaround**: If you made a mistake, you can:
1. See what was done in the audit trail
2. Manually reverse it through another action
3. Team is working on undo/rollback capabilities

---

### How long do exceptions last?

**Default: 30 days**, but you can customize:
- Set to 2 hours for emergencies
- Set to 90 days for longer needs
- Set to custom date

**System behavior**: When time expires:
- Access is automatically revoked
- Audit trail records the expiration
- User is notified (if notifications configured)
- No manual follow-up needed

---

### What happens if I create a role that conflicts with SoD rules?

**InterLock prevents it** (or requires an exception):

If you try to assign role pair that conflicts:
1. System alerts: "This would violate SoD rule X"
2. You can either:
   - Choose different roles (no conflict)
   - Create a time-bound exception (requires approval)
   - Cancel the operation

You can't silently create violations.

---

### Can I export role structures for documentation?

**Yes.** Go to **Governance Templates** → **Role Register**:
- Generate role structure (current state)
- Export as PDF or CSV
- Share with auditors, stakeholders, etc.
- Includes: Role names, permissions, who has them, last updated

---

### How often should I run health checks?

**Recommended: Weekly or after major changes.**

Built-in checks:
- **Dormancy Sweeper**: Find inactive users/roles (no changes needed if routine)
- **RBAC Drift**: Compare actual vs. intended (useful if you suspect discrepancies)
- **Privilege Footprint**: High-impact permissions
- **Future Grants**: Default permissions for new objects

Most teams run health checks on a schedule (weekly) or when suspicious.

---

### Can I test policies before deploying them?

**Yes.** When planning RLS or role changes:
1. Build in **RLS Planning** tab (test mode)
2. Run **dry-run** to preview impact
3. See what users would be affected
4. Verify correct columns are protected
5. Then deploy when ready

No risk of breaking production.

---

## Security & Compliance

### Is InterLock secure?

**Current status**:
- ✅ Audit logging (all actions recorded)
- ✅ Session-based (state cleared when user closes app)
- ✅ No hardcoded secrets (config-driven)
- 🚧 Multi-user authentication (in progress)
- 🚧 Role-based app access (planned)
- 🚧 Secrets management (planned)

**For pilot/production**: You'll want a hardened deployment with:
- HTTPS
- App-level authentication (SAML/OIDC)
- Secrets in secure vault (not config files)
- Network isolation
- Regular security audits

---

### Is this HIPAA/SOC2/PCI-compliant?

**Not yet.** Current version is suitable for:
- Internal governance demos
- Proof-of-concept deployments
- Design exploration

**For production compliance**: InterLock must have:
- Formal security audit
- Secrets management
- Role-based access control
- Audit retention policies
- Deployment hardening

Roadmap includes these improvements.

---

### Are my policies audited?

**Yes, completely.** Every action is logged:
- Who created/changed a policy
- When
- What changed
- Why (business justification for exceptions)
- Who approved it

Audit trail is exportable for compliance reviews.

---

### What if someone violates a SoD rule?

**InterLock prevents it** (can't silently happen).

But if it's discovered in the audit trail:
- System alerts: "SoD violation detected"
- You can see exactly when and how it happened
- Remediation: Create exception (with approval) or revoke one of the roles

Violations are impossible to hide—they're always auditable.

---

### Can I recover an accidentally deleted role?

**Not yet.** But:
1. Deletion is logged to audit trail
2. You can see who deleted it and when
3. You can recreate the role with the same configuration
4. History is preserved in the audit trail

**Recommendation**: Soft-delete (archive) instead of hard-delete—roles marked as "inactive" but kept in history.

---

## Technical Questions

### What database does InterLock use?

**Currently**: Session state (st.session_state) — perfect for demos, not for production.

**Coming soon**: Production database (PostgreSQL or similar) for:
- Persistent storage across sessions
- Multi-user support
- Backup/recovery
- Scaling

---

### Does InterLock slow down Snowflake?

**No.** InterLock is a separate UI layer. It:
- Reads metadata from Snowflake (view operation)
- Generates SQL statements
- You decide when to execute them

No continuous monitoring that would impact Snowflake performance.

---

### Can I integrate InterLock with my CI/CD pipeline?

**Not yet.** Currently:
- Manual approval workflows
- UI-driven execution

**Planned**: API endpoints so you can:
- Trigger role changes from CI/CD
- Automate governance workflows
- Integrate with existing automation

---

### Does InterLock work with Snowflake Native Apps?

**Not yet.** Current status:
- Standalone Streamlit app
- Can be deployed on EC2, Docker, Kubernetes, etc.

**Planned**: Snowflake Native App wrapper for:
- Native integration
- Easier deployment
- Better performance

---

## Getting Started

### How do I get started?

**Best path**:
1. Read this folder's README.md
2. Go through QUICKSTART.md
3. Run the app locally with demo data
4. Reach out with questions

**Time commitment**: 30 minutes to understand basics, 2 hours to get comfortable.

---

### Can I use demo mode to learn?

**Yes, absolutely.** Demo mode includes:
- Sample company structure
- Mock users and roles
- Fake access logs
- All features enabled

Perfect for:
- Learning workflows
- Testing before live use
- Training new team members
- Sandbox experimentation

Load demo mode from **Home** tab.

---

### What if I make a mistake in demo mode?

**No problem.** Demo mode is a sandbox:
- Reset data anytime
- No impact on real systems
- Safe to experiment
- Great for learning

---

### How long does it take to set up?

**Depends on your needs**:
- **Just exploring**: 5 minutes (run locally)
- **Small pilot**: 1 day (data import, workflows)
- **Production deployment**: 2-4 weeks (hardening, integration, testing)

---

### Do I need IT/DevOps to set this up?

**For local testing**: No, a developer can run it.

**For team deployment**: Yes, you'll want DevOps for:
- Server setup
- HTTPS/TLS
- Secrets management
- Authentication integration
- Monitoring/logging

---

## Troubleshooting

### I'm not seeing my roles in the role explorer

**Common causes**:
1. You're in demo mode (showing mock data, not your real roles)
2. Snowflake connector not configured yet (feature in progress)
3. User doesn't have permission to view role metadata

**Solution**: Check if you're viewing demo data. Load real data when Snowflake connector is available.

---

### An exception expired but access wasn't revoked

**This shouldn't happen**, but if it does:

1. Check audit trail: Did expiration trigger?
2. Manually revoke the role (temporary workaround)
3. Report to team with:
   - Exception ID
   - Expected expiration time
   - Actual revocation time (or "not revoked")

Current version should handle this, but it's worth checking.

---

### I can't provision a user because it says "Required fields missing"

**Check**:
- Email address (required)
- First name (required)
- Last name (required)
- Department (required)

All four are mandatory for standard user provisioning.

---

### The audit trail isn't showing recent changes

**Check**:
1. Are you viewing the correct date range?
2. Is filtering applied? (Remove filters)
3. Session might be cached—refresh the page

If still missing:
- Audit logging might have an issue
- Report with details (what action, when, user)

---

### Health checks say I have SoD conflicts, but I thought they were approved

**Likely cause**: The exception expired.

**Check audit trail**:
- See when it was approved
- See when it expired
- Current state: Back to conflicting

**Fix**: Create a new exception if the business need is still valid.

---

## Support & Resources

### Where do I get help?

1. **This FAQ** (you're here)
2. **In-app guides** (look for 📖 buttons)
3. **Knowledge Base tab** (searchable help)
4. **Common Use Cases** (realistic examples)
5. **Team** (reach out to InterLock team)

---

### What if my question isn't answered here?

1. Check other docs in this folder
2. Check Knowledge Base in the app
3. Ask the InterLock team

---

### How do I report a bug?

1. Describe what happened
2. Include steps to reproduce
3. Attach screenshot (if helpful)
4. Include browser/environment info
5. Send to InterLock team

---

### Can I request a feature?

**Yes!** Requests are tracked in the project plan. Share:
1. What you're trying to do
2. Why current approach doesn't work
3. How you'd like it to work
4. Use case/example

Team considers all requests for future roadmap.

---

## Next Steps

- 📖 Read [QUICKSTART.md](./QUICKSTART.md)
- 📚 Check [INTERLOCK_OVERVIEW.md](./INTERLOCK_OVERVIEW.md) for a deeper walkthrough
- 🚀 Try it: Run the app with demo mode

Still have questions? Reach out! 🎯
