# InterLock - Snowflake Governance Platform

Enterprise governance platform for Snowflake RBAC, RLS, Segregation of Duties, and compliance management.

**Deployed as a Snowflake Native App for maximum security and minimal client setup.**

---

## 🎯 What is InterLock?

InterLock is a comprehensive governance solution that runs **inside your Snowflake account**:

- **RBAC Orchestration** - Design, deploy, and manage role-based access control
- **RLS Planner** - Define and test row-level security policies
- **Segregation of Duties** - Prevent conflicting role assignments
- **Health Checks** - Monitor governance compliance
- **User Management** - Provision, deprovision, and lifecycle management
- **Monitoring & Alerts** - Track drift and governance violations
- **Integrations** - Connect to dbt, Tableau, Matillion, Okta, and more
- **Compliance Reporting** - Generate SOC2, HIPAA, GDPR, PCI-DSS reports

---

## 🚀 Quick Start for Clients

**5-Minute Installation:**

1. Go to your Snowflake account
2. Navigate to **Apps** → **Marketplace**
3. Search for "InterLock"
4. Click **Install**
5. Select database: `GOVERNANCE_DB`
6. Click **Install** again
7. Launch InterLock
8. Grant 2 permissions (click buttons)
9. Done! ✅

**No manual SQL. No database setup. Just install and use.**

---

## 📚 Documentation

### For Clients Installing InterLock
→ **[NATIVE_APP_DEPLOYMENT.md](NATIVE_APP_DEPLOYMENT.md)**
- Installation steps (5 minutes)
- Permission grants explained
- Troubleshooting guide
- What each feature does

### For Developers & Maintainers
→ **[Documentation/ARCHITECTURE.md](Documentation/ARCHITECTURE.md)**
- System design
- Component structure
- Database schema

### For Feature Reference
→ **[Documentation/Features/](Documentation/Features/)** folder
- Detailed feature specifications
- Use case guides
- Sector-specific (healthcare, finance, etc.)

---

## 📦 Native App Structure

```
manifest.yml              # App configuration, permissions, metadata
setup_script.sql          # Auto-initialization (runs on client install)
interlock.py              # Streamlit entry point
pages/                    # Multi-page dashboard
  ├─ 00_Health_Check.py   # Status and diagnostics
  ├─ 01_Permission_Grants.py
  ├─ 1_RBAC_Orchestration.py
  ├─ 2_RLS_and_CLS_Planner.py
  └─ ... (10 more pages)
src/                      # Business logic
  ├─ domain/              # Service layer
  ├─ application/         # Use cases
  ├─ infrastructure/       # Data access & integrations
  └─ ui/                  # UI components
.github/workflows/
  └─ deploy-native-app.yml # CI/CD automation
```

---

## 🔄 How It Works

### For Clients
```
Install from Marketplace
  ↓
setup_script.sql auto-runs
  ├─ Creates GOVERNANCE_DB
  ├─ Creates CONTROL_LAYER schema
  ├─ Creates 9 control tables
  └─ Initializes configuration
  ↓
Grant 2 permissions
  ↓
✅ Ready to use
```

### For You (Vendor)
```
Push code to GitHub main
  ↓
GitHub Actions triggers
  ├─ Uploads new version
  ├─ Creates release
  └─ Marks as default
  ↓
Snowflake auto-updates all clients
  ↓
✅ Done (0 per-client work)
```

---

## 🔒 Why Native App?

| Aspect | Native App | Traditional SaaS |
|--------|-----------|-----------------|
| **Data location** | Client's account ✅ | External servers ❌ |
| **Security review** | Quick ✅ | Slow ❌ |
| **Setup time** | 5 minutes ✅ | 60+ minutes ❌ |
| **Auto-updates** | Yes ✅ | Yes ✅ |
| **Your effort/client** | 0 ✅ | High ❌ |
| **Scales to 1000s** | Easy ✅ | Hard ❌ |

---

## 🛠️ Development

### Local Setup
```bash
git clone <repo-url>
cd interlock-native-app
pip install -r requirements.txt
streamlit run interlock.py
```

### Deploy to Snowflake
```bash
pip install snowflake-cli-labs
snow app upload --force
snow app version create --version <version>
snow app release create --default
```

GitHub Actions automates this on push to `main`.

---

## 📈 Scaling

Your cost is **flat** regardless of client count:

```
You maintain:    1 repo + 1 provider account = $50-100/month
Each client:     Uses their own Snowflake account
Scaling:         1 client = same cost as 1000 clients
```

---

## 🎁 Key Features

### Core
- RBAC Orchestration with drift detection
- RLS & Column Masking policies
- Segregation of Duties enforcement
- Real-time audit trail

### Management
- User provisioning lifecycle
- Authentication & network policies
- Credential rotation & expiration
- Break-glass admin access

### Visibility
- Health checks & compliance scoring
- Monitoring & alerting
- Migration planning for legacy systems
- Compliance reporting (SOC2, HIPAA, GDPR, PCI-DSS)

---

## 📝 What Was Cleaned Up

For the Native App approach, these files were removed as redundant:

- ❌ `setup.py` - Replaced by `setup_script.sql`
- ❌ `QUICKSTART.md` - Covered by `NATIVE_APP_DEPLOYMENT.md`
- ❌ `.env.example` - Not needed (Snowflake-native credentials)
- ❌ `DEPLOYMENT.md` - Specific strategies consolidated
- ❌ `pages/0_Setup_and_Onboarding.py` - Setup is automatic

**Kept & Repurposed:**
- ✅ `pages/00_Health_Check.py` - Self-service diagnostics
- ✅ `pages/01_Permission_Grants.py` - Permission wizard
- ✅ `manifest.yml` - App configuration
- ✅ `setup_script.sql` - Auto-initialization
- ✅ `.github/workflows/deploy-native-app.yml` - CI/CD

---

## 📞 Support & Documentation

- **[NATIVE_APP_DEPLOYMENT.md](NATIVE_APP_DEPLOYMENT.md)** - Complete deployment guide
- **[Documentation/Features/](Documentation/Features/)** - Feature specifications
- **Health Check Page** - Built-in diagnostics in every client instance
- **Permission Grants Page** - UI-guided permission setup

---

## 🎉 Summary

InterLock is production-ready as a **Snowflake Native App**:

✅ **For clients:** 5-minute install, zero manual setup  
✅ **For you:** One codebase, automatic updates for all clients  
✅ **For security:** Data stays inside client Snowflake accounts  
✅ **For scale:** Flat cost regardless of client count  

**Ready to submit to Snowflake Marketplace.** 🚀
