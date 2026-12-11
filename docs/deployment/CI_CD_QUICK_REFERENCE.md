# CI/CD Quick Reference

Full detail, including known pipeline gaps: [CI_CD_SETUP.md](CI_CD_SETUP.md).

## Flow

```
feat/*  ──MR──►  dev-layer  ──MR──►  main
                    │                  │
             deploy_dev (auto)   deploy_prod (manual)
                    ▼                  ▼
             INTERLOCK_DEV         INTERLOCK
```

## GitLab variables (Settings → CI/CD → Variables, Masked + Protected)

| Dev | Prod |
|---|---|
| `SNOWFLAKE_CONNECTION_DEV` | `SNOWFLAKE_CONNECTION_PROD` |
| `SNOWFLAKE_PASSWORD_DEV` | `SNOWFLAKE_PASSWORD_PROD` |

Optional: `DOCKERFILE_PATH` (default `Dockerfile`).

The deploy script itself reads `SNOWFLAKE_PASSWORD`, so the pipeline must map the `_DEV`/`_PROD` variable onto it (see "Known pipeline gaps" in CI_CD_SETUP.md).

## Common commands

```bash
# Start a feature
git checkout -b feat/my-feature dev-layer
git push origin feat/my-feature        # then open an MR targeting dev-layer

# Deploy from your machine
export SNOWFLAKE_PASSWORD="..."
python deploy-app-package.py --connection <profile> --environment dev
```

## Environments

| | App | Package DB | Image repo | Trigger |
|---|---|---|---|---|
| dev | `INTERLOCK_DEV` | `INTERLOCK_DEV_PKG` | `interlock_dev_images` | Auto on merge to `dev-layer` |
| prod | `INTERLOCK` | `INTERLOCK_PKG` | `interlock_images` | Manual play button on `main` |

## Checking a deployment

**CI/CD → Pipelines** → pipeline → `deploy_dev` or `deploy_prod` job log.

## Troubleshooting

- **Dev job didn't run:** you must merge to `dev-layer`, not `main`.
- **Prod job waiting:** it is `when: manual`; press play in the pipeline.
- **Password not set / profile not found / docker missing:** see the known pipeline gaps in CI_CD_SETUP.md.
