# CI/CD Setup Guide - GitFlow with Dev & Prod Environments

This guide explains how to set up secure SPCS deployment with separate development and production environments using GitLab CI.

## 📊 Branching Strategy

```
main (Production)
  ↑
  └─ Merge request from dev-layer (requires review)
     
dev-layer (Development/Testing)
  ↑
  └─ Merge requests from feature/fix branches
  
feature/fix-* (Local Development)
  └─ Work locally, test, then merge to dev-layer
```

### Deployment Flow
- **feature/* → dev-layer**: Auto-deploys to dev Snowflake (`INTERLOCK_DEV`)
- **dev-layer → main**: Manual approval, then deploys to prod Snowflake (`INTERLOCK`)

## 🔐 Security Best Practices

✅ **DO:**
- Store credentials in CI/CD platform secrets
- Use environment variables at runtime
- Rotate credentials regularly
- Use protected/masked variables

❌ **DON'T:**
- Commit `.env` files to Git
- Hardcode passwords in scripts
- Store secrets in code or configuration files
- Use unencrypted credentials

---

## GitLab CI Setup

### 1. Create CI/CD Variables

1. Go to your GitLab project
2. **Settings** → **CI/CD** → **Variables**
3. Click **Add variable**

**Create DEV variables:**

- **Key:** `SNOWFLAKE_CONNECTION_DEV`
  - **Value:** your dev account connection name
  - **Protected:** ✅ (dev Snowflake environment)
  - **Masked:** ✅

- **Key:** `SNOWFLAKE_PASSWORD_DEV`
  - **Value:** your dev Snowflake password
  - **Protected:** ✅ (dev Snowflake environment)
  - **Masked:** ✅

**Create PROD variables:**

- **Key:** `SNOWFLAKE_CONNECTION_PROD`
  - **Value:** your prod account connection name
  - **Protected:** ✅ (main branch only)
  - **Masked:** ✅

- **Key:** `SNOWFLAKE_PASSWORD_PROD`
  - **Value:** your prod Snowflake password
  - **Protected:** ✅ (main branch only)
  - **Masked:** ✅

### 2. Set Up Branch Protection

1. Go to **Settings** → **Repository** → **Protected branches**
2. Click **Add protection**

**Protect dev-layer:**
- Branch: `dev-layer`
- Allowed to push: Maintainers
- Allowed to merge: Maintainers (require 1+ approval)
- Require code owner approval: ✅

**Protect main:**
- Branch: `main`
- Allowed to push: Maintainers only
- Allowed to merge: Maintainers (require 2+ approvals)
- Require code owner approval: ✅
- Require all pipeline success: ✅

### 3. Pipeline Configuration

The pipeline lives at the repo root in `.gitlab-ci.yml` and is already active — no copying needed. It defines two jobs, `deploy_dev` and `deploy_prod`; each one runs `deploy-app-package.py`, which builds and pushes the Docker image itself as part of deployment, so there's no separate build stage.

### 4. Trigger Deployments

**Development (dev-layer branch):**
1. Push to `dev-layer` (auto-deploy after merge)
2. Go to **CI/CD** → **Pipelines**
3. `deploy_dev` job auto-runs
4. Deploy goes to `INTERLOCK_DEV` (development)

**Production (main branch):**
1. Merge `dev-layer` → `main`
2. Go to **CI/CD** → **Pipelines**
3. Click `deploy_prod` job
4. Click the **play** button
5. Manual deployment to `INTERLOCK` (production)

### 5. View Deployment Logs

- **CI/CD** → **Pipelines**
- Click pipeline number
- Click `deploy_dev` or `deploy_prod` job
- View full deployment logs

---

## Environment Variables Reference

The deployment script reads these environment variables:

| Variable | Required | Default | Used In |
|----------|----------|---------|---------|
| `SNOWFLAKE_PASSWORD_DEV` | ✅ Dev | - | dev-layer → INTERLOCK_DEV |
| `SNOWFLAKE_CONNECTION_DEV` | ✅ Dev | - | dev-layer → INTERLOCK_DEV |
| `SNOWFLAKE_PASSWORD_PROD` | ✅ Prod | - | main → INTERLOCK |
| `SNOWFLAKE_CONNECTION_PROD` | ✅ Prod | - | main → INTERLOCK |
| `DEPLOY_ENV` | No | `prod` | Determines app name (dev/prod) |
| `DOCKERFILE_PATH` | No | `Dockerfile` | Path to Dockerfile |

### App Names by Environment

| Environment | App Name | Package Name | Image Repo |
|-------------|----------|--------------|------------|
| **dev** | `INTERLOCK_DEV` | `INTERLOCK_DEV_PKG` | `interlock_dev_images` |
| **prod** | `INTERLOCK` | `INTERLOCK_PKG` | `interlock_images` |

---

## Branching Strategy & Workflow

### Step-by-Step Development Workflow

#### 1. Create Feature Branch (Local)
```bash
# Start from dev-layer
git checkout dev-layer
git pull origin dev-layer

# Create feature branch
git checkout -b feat/my-feature dev-layer

# Make changes and commit
git add .
git commit -m "feat: add new feature"
```

#### 2. Test Locally (Optional)
```bash
# Test locally before pushing (optional)
export SNOWFLAKE_PASSWORD="your_dev_password"
python deploy-app-package.py --connection dev-account --environment dev
```

#### 3. Push and Create a Merge Request to dev-layer
```bash
# Push to feature branch
git push origin feat/my-feature

# Create a merge request to dev-layer on GitLab
# CI will run automatically
```

#### 4. Review & Merge to dev-layer
- Team reviews your merge request
- Tests/checks pass
- Merge to `dev-layer`
- **Auto-deploys to INTERLOCK_DEV** (dev Snowflake)
- Test thoroughly in dev environment

#### 5. Create a Merge Request from dev-layer to main
```bash
# Once satisfied with testing in dev:
# Create merge request: dev-layer → main
# This requires another review
```

#### 6. Approve & Deploy to Prod
- Team lead reviews changes
- Merges `dev-layer` → `main`
- **Manual trigger** for production deployment (`deploy_prod` job, play button)
- Deploys to **INTERLOCK** (prod Snowflake)
- Production live!

### Typical Timeline
```
Monday
  - Create feat/ci-cd branch, push changes
  - Create merge request to dev-layer
  - Team reviews

Tuesday  
  - Merge to dev-layer
  - Auto-deploy to INTERLOCK_DEV
  - Test in dev Snowflake
  - Fixes and refinements as needed

Wednesday
  - Create merge request dev-layer → main
  - Team review

Thursday
  - Merge to main
  - Manually trigger deploy_prod job
  - Deploy to INTERLOCK (prod)
  - Production live!
```

---

## Local Development (Without CI/CD)

For testing locally before committing:

```bash
# Set password temporarily (not in a file)
export SNOWFLAKE_PASSWORD="your_password"

# Deploy
python deploy-app-package.py --connection personal-testing
```

**Never add `.env` files to version control!**

---

## Deployment Flow

```
Push to dev-layer / main
    ↓
GitLab Pipeline triggered
    ↓
deploy_dev (auto, on dev-layer) or deploy_prod (manual, on main)
    ↓
deploy-app-package.py builds the Docker image, pushes it, and updates the app
    ↓
Snowflake Native App updated
    ↓
View logs in Pipelines tab
```

---

## Troubleshooting

### "SNOWFLAKE_PASSWORD environment variable not set"

**Cause:** Variable not configured in GitLab

**Fix:** Settings → CI/CD → Variables → check the variable exists and is spelled correctly

### Deployment fails with "Authentication failed"

**Cause:** Wrong password or account identifier

**Fix:**
1. Verify credentials in Snowflake
2. Update the variable in GitLab
3. Re-run the pipeline

### "Docker push failed: authentication denied"

**Cause:** Docker not authenticated with Snowflake registry

**Fix:** Script handles this automatically, but verify:
- Docker is installed on the runner
- `SNOWFLAKE_PASSWORD` is set correctly
- Snowflake account identifier is correct

### Pipeline doesn't trigger automatically

**Cause:** Branch protection or `only:` filter issue

**Fix:**
- Check the job's `only:` rule in `.gitlab-ci.yml` (`dev-layer` or `main`)
- Verify you pushed to the right branch (not a feature branch)
- Manually trigger from **CI/CD** → **Pipelines** → **Run pipeline**

---

## Security Checklist

- [ ] Variables are marked as **Protected** (production branch only)
- [ ] Variables are marked as **Masked** (hidden in logs)
- [ ] No `.env` files in Git
- [ ] `.env` is in `.gitignore`
- [ ] Credentials rotated regularly
- [ ] Audit logs reviewed periodically
- [ ] Different credentials for dev/staging/prod

---

## Next Steps

1. Add the variables to GitLab CI/CD settings
2. Push a change to `dev-layer` to trigger a dev deployment
3. Monitor the pipeline logs
4. Verify app updated in Snowflake

For questions, see [SPCS_DEPLOYMENT_GUIDE.md](SPCS_DEPLOYMENT_GUIDE.md)
