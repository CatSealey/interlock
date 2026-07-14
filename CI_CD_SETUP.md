# CI/CD Setup Guide - Secure Credentials Management

This guide explains how to set up secure SPCS deployment using GitHub Actions or GitLab CI without storing credentials in your repository.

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

## GitHub Actions Setup

### 1. Add Repository Secret

1. Go to your GitHub repository
2. **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Create secrets:
   - **Name:** `SNOWFLAKE_PASSWORD`
   - **Value:** Your Snowflake password
   - Click **Add secret**

### 2. Enable Workflow

The workflow file already exists at `.github/workflows/deploy-spcs.yml`

Trigger deployment:
- Push to `main` branch automatically deploys
- Or use **Actions** tab → **Deploy to Snowflake SPCS** → **Run workflow**

### 3. View Logs

1. Go to **Actions** tab
2. Click the workflow run
3. Click the job to see deployment logs

### 4. Optional: Multiple Environments

Create separate secrets for different environments:

```
SNOWFLAKE_PASSWORD_DEV
SNOWFLAKE_PASSWORD_STAGING
SNOWFLAKE_PASSWORD_PROD
```

Then in the workflow, use:
```yaml
SNOWFLAKE_PASSWORD: ${{ secrets.SNOWFLAKE_PASSWORD_PROD }}
```

---

## GitLab CI Setup

### 1. Add CI/CD Variables

1. Go to your GitLab project
2. **Settings** → **CI/CD** → **Variables**
3. Click **Add variable**
4. Create variable:
   - **Key:** `SNOWFLAKE_PASSWORD`
   - **Value:** Your Snowflake password
   - **Protected:** ✅ (only on protected branches)
   - **Masked:** ✅ (hide in logs)
   - Click **Add variable**

### 2. Copy Pipeline Configuration

1. Copy `.gitlab-ci-example.yml` content
2. Paste into your `.gitlab-ci.yml` file
3. Commit and push

### 3. Trigger Deployment

**Option A: Manual Trigger**
- Go to **CI/CD** → **Pipelines**
- Find the latest pipeline
- Click the **play** button next to `deploy_spcs` job

**Option B: Automatic on Push**
Remove the `when: manual` line to deploy automatically on every push to `main`

### 4. View Logs

- Go to **CI/CD** → **Pipelines**
- Click pipeline number
- Click `deploy_spcs` job
- View full deployment logs

### 5. Optional: Multiple Environments

Create environment-specific variables:
- `SNOWFLAKE_PASSWORD_DEV`
- `SNOWFLAKE_PASSWORD_STAGING`
- `SNOWFLAKE_PASSWORD_PROD`

Then in `.gitlab-ci.yml`:
```yaml
variables:
  SNOWFLAKE_PASSWORD: $SNOWFLAKE_PASSWORD_PROD  # for production
```

---

## Environment Variables Reference

The deployment script reads these environment variables:

| Variable | Required | Default | Source |
|----------|----------|---------|--------|
| `SNOWFLAKE_PASSWORD` | ✅ Yes | - | CI/CD secret |
| `SNOWFLAKE_CONNECTION` | No | `personal-testing` | CI/CD variable or `--connection` flag |
| `DOCKERFILE_PATH` | No | `Dockerfile` | CI/CD variable or `--dockerfile` flag |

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

### GitHub Actions
```
Push to main
    ↓
GitHub detects push
    ↓
Workflow runs (pulls secrets)
    ↓
build_image job (builds Docker image)
    ↓
deploy_spcs job (runs deploy-app-package.py with secrets)
    ↓
Snowflake Native App updated
    ↓
View logs in Actions tab
```

### GitLab CI
```
Push to main
    ↓
GitLab Pipeline triggered
    ↓
build_image job runs (optional manual trigger for deploy)
    ↓
deploy_spcs job (requires manual approval, uses secrets)
    ↓
Snowflake Native App updated
    ↓
View logs in Pipelines tab
```

---

## Troubleshooting

### "SNOWFLAKE_PASSWORD environment variable not set"

**Cause:** Secret not configured in CI/CD platform

**Fix:**
- **GitHub:** Settings → Secrets and variables → Actions → Check secret exists
- **GitLab:** Settings → CI/CD → Variables → Check variable exists

### Deployment fails with "Authentication failed"

**Cause:** Wrong password or account identifier

**Fix:**
1. Verify credentials in Snowflake
2. Update secret in CI/CD platform
3. Re-run pipeline

### "Docker push failed: authentication denied"

**Cause:** Docker not authenticated with Snowflake registry

**Fix:** Script handles this automatically, but verify:
- Docker is installed on runner
- SNOWFLAKE_PASSWORD is set correctly
- Snowflake account identifier is correct

### Workflow doesn't trigger automatically

**Cause:** Branch protection or filter issue

**Fix:**
- Check workflow `on:` trigger (should be `branches: [main]`)
- Verify you pushed to `main` branch (not feature branch)
- Manually trigger from Actions tab

---

## Security Checklist

- [ ] Secrets are marked as **Protected** (production branch only)
- [ ] Secrets are marked as **Masked** (hidden in logs)
- [ ] No `.env` files in Git
- [ ] `.env` is in `.gitignore`
- [ ] Credentials rotated regularly
- [ ] Audit logs reviewed periodically
- [ ] Different credentials for dev/staging/prod

---

## Next Steps

1. Add the secret to your CI/CD platform
2. Push a change to `main` to trigger deployment
3. Monitor the pipeline logs
4. Verify app updated in Snowflake

For questions, see [SPCS_DEPLOYMENT_GUIDE.md](SPCS_DEPLOYMENT_GUIDE.md)
