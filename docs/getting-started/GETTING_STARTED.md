# InterLock Getting Started Guide

Complete guide from installation to production deployment.

---

## 📋 Prerequisites

Before you begin, ensure you have:

- **macOS/Linux/Windows** with a terminal
- **Git** installed: `git --version`
- **Python 3.11+**: `python --version`
- **Docker Desktop** running (for deployment)
- **Snowflake Account** with ACCOUNTADMIN role
- **GitLab** repository access

---

## 🚀 Installation (5 minutes)

### 1. Clone the Repository

```bash
git clone <this-repository-url>
cd interlock-database-governance
```

### 2. Create Python Virtual Environment

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python -c "import streamlit; import snowflake.connector; print('✅ All dependencies installed')"
```

---

## 🔐 Configure Snowflake Credentials

Credentials are stored in three different places depending on the environment:

### 1️⃣ Local Development Setup

Create a config file for local development (NOT committed to Git):

```bash
mkdir -p ~/.snowflake
cat > ~/.snowflake/config.toml << 'EOF'
[personal-testing]
account = "xy12345.us-east-1"
user = "your_username"
password = "your_password"
warehouse = "COMPUTE_WH"
role = "ACCOUNTADMIN"

[dev-interlock]
account = "dev123.us-east-1"
user = "your_username"
password = "your_password"
warehouse = "COMPUTE_WH"
role = "ACCOUNTADMIN"

[prod-interlock]
account = "prod456.us-east-1"
user = "your_username"
password = "your_password"
warehouse = "COMPUTE_WH"
role = "ACCOUNTADMIN"
EOF

# Set file permissions (local file only)
chmod 600 ~/.snowflake/config.toml
```

**Never commit this file to Git!** It's already in `.gitignore`.

### 2️⃣ CI/CD Variables Setup (GitLab)

Store variables at: **Settings** → **CI/CD** → **Variables**

Create **4 variables:**

**Development Variables:**
- `SNOWFLAKE_CONNECTION_DEV` = `dev-interlock` (Protected: ✅, Masked: ✅)
- `SNOWFLAKE_PASSWORD_DEV` = `your_dev_password` (Protected: ✅, Masked: ✅)

**Production Variables:**
- `SNOWFLAKE_CONNECTION_PROD` = `prod-interlock` (Protected: ✅, Masked: ✅)
- `SNOWFLAKE_PASSWORD_PROD` = `your_prod_password` (Protected: ✅, Masked: ✅)

### Test Local Connection

```bash
python -c "
import snowflake.connector
conn = snowflake.connector.connect(connection_name='personal-testing')
print('✅ Connected to Snowflake')
conn.close()
"
```

### 🔒 Where Are Secrets Stored? (Summary)

| Environment | Location | Storage Method | Protection |
|-------------|----------|-----------------|------------|
| **Local Dev** | `~/.snowflake/config.toml` | File-based config | Not in Git, local only |
| **Local Testing** | `SNOWFLAKE_PASSWORD` env var | Manual `export` | Not stored permanently |
| **CI/CD Dev** | GitLab Settings | Encrypted CI/CD variables | Masked in logs |
| **CI/CD Prod** | GitLab Settings | Encrypted CI/CD variables | Masked + Protected branch |
| **Runtime** | Environment variables | Passed by CI/CD workflow | Not visible in code |

### ✅ Security Checklist

- [ ] Created `~/.snowflake/config.toml` locally
- [ ] Added `.snowflake/` to `.gitignore` (already done)
- [ ] Created 4 CI/CD variables in GitLab (Settings → CI/CD → Variables)
- [ ] Marked **all** CI/CD secrets as "Masked" (both dev and prod)
- [ ] Marked **all** CI/CD secrets as "Protected" (both dev and prod environments)
- [ ] Verified connection: `python -c "import snowflake.connector; ..."`
- [ ] Verified config is NOT in Git: `git status`

---

## 💻 Local Development Workflow

### 1. Create Feature Branch

```bash
# Always branch from dev-layer, not main
git checkout -b feat/your-feature dev-layer
```

### 2. Make Changes

Edit files in your IDE, then run locally to test:

```bash
# Set password for local testing
export SNOWFLAKE_PASSWORD="your_password"

# Run the app locally
streamlit run interlock.py
```

Visit `http://localhost:8501` to test your changes.

### 3. Commit and Push

```bash
git add .
git commit -m "feat: describe your changes"
git push origin feat/your-feature
```

### 4. Create Merge Request

1. Go to GitLab
2. Create merge request: `feat/your-feature` → `dev-layer`
3. Add description of changes
4. Request review from team

### 5. Merge to dev-layer

Once approved:
1. Merge the merge request to `dev-layer`
2. **Automatic deployment** starts → `INTERLOCK_DEV` (the `deploy_dev` job in `.gitlab-ci.yml`)
3. Test in dev Snowflake (typically 24-48 hours)

---

## 🧪 Testing in Development

### Access Dev App

After merge to `dev-layer`:

```sql
-- In Snowflake, view your dev app
SELECT * FROM information_schema.applications WHERE NAME = 'INTERLOCK_DEV';
```

### Test Checklist

- [ ] App loads without errors
- [ ] Can connect to Snowflake
- [ ] All features work as expected
- [ ] No console errors (check browser F12)
- [ ] Performance acceptable

### Debug Issues

```bash
# View deployment logs in GitLab CI
# Go to: CI/CD → Pipelines → Click pipeline → deploy_dev

# View app logs in Snowflake
SELECT * FROM INTERLOCK_DEV.logs ORDER BY timestamp DESC LIMIT 100;
```

---

## 📦 Deploy to Production

### Prerequisites

- ✅ Code tested in dev
- ✅ PR reviewed and approved
- ✅ All team feedback addressed

### 1. Create Merge Request: dev-layer → main

```bash
# In GitLab, create a merge request from dev-layer to main
# Add testing summary: what was tested, how it performed
# Request 2 approvals (team lead + one other)
```

### 2. Merge to main

Once approved, merging makes the `deploy_prod` job available in `.gitlab-ci.yml` — it does not run automatically.

### 3. Trigger the Deployment

1. Go to **CI/CD** → **Pipelines**
2. Find the `deploy_prod` job
3. Click the **play** button
4. Confirm deployment

### 4. Production Live!

Once approved:
- App deploys to `INTERLOCK` (production)
- Verify in Snowflake: `INTERLOCK` app
- Monitor logs and performance

---

## 🔄 Complete Workflow Timeline

```
Monday (Local Dev)
├─ git checkout -b feat/new-rbac dev-layer
├─ Make changes and test locally
├─ git push origin feat/new-rbac
└─ Create PR to dev-layer

Tuesday (Dev Testing)
├─ Team reviews PR
├─ Merge to dev-layer
├─ Auto-deploy to INTERLOCK_DEV
├─ Test in dev Snowflake
└─ Make refinements if needed

Wednesday (Merge to Main)
├─ Create PR dev-layer → main
├─ 2 team leads review
├─ Merge to main
└─ deploy-prod.yml starts

Thursday (Production)
├─ Environment reviewers approve
├─ Manual trigger deployment
├─ INTERLOCK updated in production
└─ 🎉 Live!
```

---

## 🛠️ Common Tasks

### Run Tests Locally

```bash
# Run unit tests
pytest tests/unit/

# Run integration tests (requires Snowflake connection)
pytest tests/integration/
```

### View App Status

```bash
# Dev app
python -c "
import snowflake.connector
conn = snowflake.connector.connect(connection_name='dev-interlock')
cursor = conn.cursor()
cursor.execute('SELECT * FROM INFORMATION_SCHEMA.APPLICATIONS WHERE NAME = \"INTERLOCK_DEV\"')
print(cursor.fetchall())
conn.close()
"

# Prod app
python -c "
import snowflake.connector
conn = snowflake.connector.connect(connection_name='prod-interlock')
cursor = conn.cursor()
cursor.execute('SELECT * FROM INFORMATION_SCHEMA.APPLICATIONS WHERE NAME = \"INTERLOCK\"')
print(cursor.fetchall())
conn.close()
"
```

### Deploy Manually (Local Testing Only)

```bash
# Deploy to dev (default, safest option)
export SNOWFLAKE_PASSWORD="your_password"
python deploy-app-package.py --connection dev-interlock

# Deploy to prod (only after approving the deploy_prod job in GitLab!)
export SNOWFLAKE_PASSWORD="your_password"
python deploy-app-package.py --connection prod-interlock --environment prod
```

### Update Docker Image Locally

```bash
# Build and test image
docker build -t interlock:latest .
docker run -p 8501:8501 interlock:latest

# Visit http://localhost:8501 to test
```

---

## ❓ Troubleshooting

### "Connection refused" or "Cannot connect to Snowflake"

```bash
# Check credentials
cat ~/.snowflake/config.toml

# Test connection
python -c "import snowflake.connector; conn = snowflake.connector.connect(connection_name='personal-testing'); conn.close(); print('✅')"

# Verify account identifier format: xy12345.us-east-1
```

### "App loads but can't connect to database"

```sql
-- In Snowflake, check if database exists
SHOW DATABASES;

-- Run setup script manually if needed
SOURCE setup_script.sql;
```

### Deployment not triggering

```bash
# Check you merged to correct branch
git branch -v

# Check pipeline status in GitLab CI/CD → Pipelines
# If failed, click job to see error logs
```

### Docker build fails

```bash
# Check Docker is running
docker ps

# Rebuild with verbose output
docker build --progress=plain -t interlock:latest .

# Check requirements.txt for invalid packages
pip install -r requirements.txt
```

---

## 📚 Full Documentation

For more details, see:

- **[CI_CD_QUICK_REFERENCE.md](../deployment/CI_CD_QUICK_REFERENCE.md)** - Quick command reference
- **[CI_CD_SETUP.md](../deployment/CI_CD_SETUP.md)** - Complete CI/CD configuration
- **[SPCS_DEPLOYMENT_GUIDE.md](../deployment/SPCS_DEPLOYMENT_GUIDE.md)** - SPCS technical details

---

## 🎯 Quick Commands Cheatsheet

```bash
# Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Local development
streamlit run interlock.py

# Deploy to dev (default, safe)
export SNOWFLAKE_PASSWORD="your_password"
python deploy-app-package.py --connection dev-interlock

# Deploy to prod (after CI/CD approval)
export SNOWFLAKE_PASSWORD="your_password"
python deploy-app-package.py --connection prod-interlock --environment prod

# Git workflow
git checkout -b feat/name dev-layer  # Create feature branch
git push origin feat/name              # Push to GitLab
# Create a merge request, merge to dev-layer, test, merge to main, trigger deploy_prod in CI/CD
```

---

## 🤔 Need Help?

1. Check troubleshooting section above
2. Review [CI_CD_SETUP.md](../deployment/CI_CD_SETUP.md) for detailed CI/CD issues
3. Check GitLab CI/CD → Pipelines logs for deployment errors
4. Check Snowflake app logs: `SELECT * FROM INTERLOCK_DEV.logs`

---

**You're ready to develop! 🚀**
