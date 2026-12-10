# CI/CD Setup Guide

How InterLock is deployed to Snowflake (SPCS) from GitLab CI, with separate dev and prod environments. The pipeline is [.gitlab-ci.yml](../../.gitlab-ci.yml); the deploy logic is [deploy-app-package.py](../../deploy-app-package.py). For a one-page summary see [CI_CD_QUICK_REFERENCE.md](CI_CD_QUICK_REFERENCE.md).

> Snowflake is the only deployment target today. Other platforms (e.g. Databricks) will need their own deploy path; see [ADDING_A_DATABASE_PROVIDER.md](../getting-started/ADDING_A_DATABASE_PROVIDER.md).

## Branching and deployment flow

```
feat/* ──MR──► dev-layer ──MR──► main
                  │                 │
          deploy_dev (auto)   deploy_prod (manual)
                  │                 │
           INTERLOCK_DEV        INTERLOCK
```

| Branch | Job | Trigger | Result |
|---|---|---|---|
| `dev-layer` | `deploy_dev` | Automatic after merge | Deploys `INTERLOCK_DEV` |
| `main` | `deploy_prod` | Manual (play button in **CI/CD → Pipelines**) | Deploys `INTERLOCK` |

Feature branches (`feat/*`) are not deployed by CI. Merge requests target `dev-layer`; once verified in dev, a merge request from `dev-layer` to `main` promotes the change.

## GitLab setup

### 1. CI/CD variables

**Settings → CI/CD → Variables**, all **Masked**, and **Protected** so they are only exposed to protected branches:

| Key | Used by |
|---|---|
| `SNOWFLAKE_CONNECTION_DEV` | `deploy_dev` (`--connection`) |
| `SNOWFLAKE_PASSWORD_DEV` | dev registry login |
| `SNOWFLAKE_CONNECTION_PROD` | `deploy_prod` (`--connection`) |
| `SNOWFLAKE_PASSWORD_PROD` | prod registry login |
| `DOCKERFILE_PATH` (optional) | Defaults to `Dockerfile` |

Protect `dev-layer` and `main` as protected branches so protected variables are available to them.

### 2. Branch protection

**Settings → Repository → Protected branches**:
- `dev-layer`: merge by Maintainers, 1+ approval.
- `main`: push by Maintainers only, 2+ approvals, pipelines must succeed.

## How the deploy script reads configuration

`deploy-app-package.py` reads:

| Input | Source | Default |
|---|---|---|
| `--connection` / `SNOWFLAKE_CONNECTION` | Named profile in `~/.snowflake/config.toml` | `personal-testing` |
| `--environment` / `DEPLOY_ENV` | `dev` or `prod` | `dev` |
| `--dockerfile` / `DOCKERFILE_PATH` | Path to Dockerfile | `Dockerfile` |
| `SNOWFLAKE_PASSWORD` | Environment variable (required) | none |

Account, user, warehouse and role come from the named connection profile, not from individual environment variables.

### Known pipeline gaps

These are in `.gitlab-ci.yml` today and should be fixed before relying on the pipeline:

1. **Password variable name.** The script requires `SNOWFLAKE_PASSWORD`, but the pipeline only defines `SNOWFLAKE_PASSWORD_DEV` / `_PROD`. Each job needs `SNOWFLAKE_PASSWORD: $SNOWFLAKE_PASSWORD_DEV` (or `_PROD`) in its `variables:`.
2. **Connection profile.** `--connection` expects a profile name in `~/.snowflake/config.toml`, which does not exist on a fresh runner. The runner needs a config file (for example written from a file-type CI variable) or the script needs to accept connection parameters directly.
3. **Docker.** The jobs run in `python:3.11-slim`, which has no Docker CLI or daemon, but the script runs `docker build` and `docker push`. The jobs need Docker-in-Docker or a runner with Docker access.
4. **Application package.** The script creates a database named after the package and then runs `CREATE APPLICATION ... FROM APPLICATION PACKAGE`; it does not create an application package. Confirm this works end to end in a real account.

## Environments

| Environment | App | Package database | Image repository |
|---|---|---|---|
| dev | `INTERLOCK_DEV` | `INTERLOCK_DEV_PKG` | `interlock_dev_images` |
| prod | `INTERLOCK` | `INTERLOCK_PKG` | `interlock_images` |

## Developer workflow

```bash
git checkout dev-layer && git pull origin dev-layer
git checkout -b feat/my-feature
# ...work, commit...
git push origin feat/my-feature      # open a merge request targeting dev-layer
```

After merge to `dev-layer`, `deploy_dev` runs; test in `INTERLOCK_DEV`. Then open a merge request `dev-layer` → `main`, and after merge trigger `deploy_prod` manually.

To deploy from your own machine instead of CI, see [SPCS_QUICKSTART.md](SPCS_QUICKSTART.md).

## Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| `SNOWFLAKE_PASSWORD environment variable not set` | The pipeline does not map `SNOWFLAKE_PASSWORD_DEV`/`_PROD` to `SNOWFLAKE_PASSWORD` (see gap 1) |
| Connection / profile errors | No matching profile in `~/.snowflake/config.toml` on the runner (gap 2) |
| `docker: command not found` | Runner image has no Docker (gap 3) |
| Registry authentication denied | Wrong password, or wrong account/user in the connection profile |
| Dev job doesn't run | You didn't merge to `dev-layer`; the job is restricted by `only: dev-layer` |
| Prod job stuck | By design: `deploy_prod` is `when: manual` |
| Variables missing in job | Variable is Protected but the branch is not protected |

## Security checklist

- [ ] Variables are Masked and Protected
- [ ] `.env` files and passwords are never committed
- [ ] Separate credentials for dev and prod
- [ ] Credentials rotated regularly
- [ ] `main` requires 2 approvals; `deploy_prod` stays manual
