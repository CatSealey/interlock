# CI/CD Quick Reference

## 🎯 Your Branching Strategy

```
main (Production)                 INTERLOCK (prod)
  ↑
  ├─ Requires 2 approvals
  ├─ Requires environment review
  └─ Manual deployment trigger

dev-layer (Development)           INTERLOCK_DEV (dev)
  ↑
  ├─ Requires 1 approval
  └─ Auto-deploys on merge

feat/* (Feature/Fix)
  ├─ Work locally
  ├─ Create merge request to dev-layer
  └─ Delete after merge
```

---

## 📋 GitLab CI Variables Required

### Development Variables
```
SNOWFLAKE_CONNECTION_DEV (Protected, Masked)
SNOWFLAKE_PASSWORD_DEV (Protected, Masked)
```

### Production Variables  
```
SNOWFLAKE_CONNECTION_PROD (Protected: main only, Masked)
SNOWFLAKE_PASSWORD_PROD (Protected: main only, Masked)
```

### Setup Steps
1. Go to Settings → CI/CD → Variables
2. Click "Add variable" for each
3. Set Protected/Masked accordingly
4. Done!

---

## 🚀 How Deployments Work

### Dev Deployment (Auto)
```
feature branch → dev-layer merge request
                    ↓
                Team reviews
                    ↓
                Merge to dev-layer
                    ↓
            deploy_dev job auto-runs
                    ↓
            Deploy to INTERLOCK_DEV
                    ↓
            Test in Dev Snowflake
```

### Prod Deployment (Manual Approval)
```
dev-layer → main merge request
      ↓
Team reviews (2 approvers)
      ↓
Merge to main
      ↓
deploy_prod job becomes available
      ↓
Someone clicks the play button in CI/CD → Pipelines
      ↓
Deploy to INTERLOCK
      ↓
Live in Production!
```

---

## ⚡ Common Commands

### Create Feature Branch
```bash
git checkout -b feat/my-feature dev-layer
```

### Push and Create a Merge Request
```bash
git push origin feat/my-feature
# Then create a merge request on GitLab, targeting dev-layer
```

### Local Testing (Dev)
```bash
export SNOWFLAKE_PASSWORD_DEV="your_password"
python deploy-app-package.py \
  --connection dev-account \
  --environment dev
```

### Check Deployment Status

- Go to **CI/CD** → **Pipelines**
- Click the pipeline number
- Click `deploy_dev` or `deploy_prod` job

---

## 🔐 Security Checklist

- [ ] Dev variables created (masked + protected)
- [ ] Prod variables created (masked + protected)
- [ ] main branch requires 2 approvals
- [ ] dev-layer requires 1 approval
- [ ] `deploy_prod` requires manual trigger (`when: manual` in `.gitlab-ci.yml`)
- [ ] Branch protection rules configured

---

## 📊 Environments in Snowflake

### Development
- **App:** `INTERLOCK_DEV`
- **Package:** `INTERLOCK_DEV_PKG`
- **Repo:** `interlock_dev_images`
- **When:** After merge to dev-layer
- **Who can trigger:** Anyone (after merge)

### Production
- **App:** `INTERLOCK`
- **Package:** `INTERLOCK_PKG`
- **Repo:** `interlock_images`
- **When:** After manual approval
- **Who can trigger:** Maintainers with pipeline access

---

## ❓ Troubleshooting

### Dev deployment not triggering?
- Check you merged to `dev-layer` (not main)
- Check the `deploy_dev` job's `only:` rule in `.gitlab-ci.yml`

### Prod deployment stuck?
- `deploy_prod` is `when: manual` by design — go to CI/CD → Pipelines and click the play button on the job

### Wrong Snowflake account?
- Verify connection names match your `~/.snowflake/config.toml`
- Check the CI/CD variables are correct in GitLab

### Variables not found?
- Check spelling (case-sensitive)
- Verify they're set at the right project/group level

---

## 📚 Full Documentation

See [CI_CD_SETUP.md](CI_CD_SETUP.md) for complete setup guide and troubleshooting.
