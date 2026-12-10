# SPCS Deployment Quick Start

Deploy InterLock to Snowflake as a container (SPCS) Native App from your machine. Background and troubleshooting: [SPCS_DEPLOYMENT_GUIDE.md](SPCS_DEPLOYMENT_GUIDE.md). Automated deploys: [CI_CD_SETUP.md](CI_CD_SETUP.md).

## Pre-flight

- [ ] Docker running: `docker ps`
- [ ] A named profile in `~/.snowflake/config.toml` (account, user, warehouse, role)
- [ ] A role that can create databases and image repositories (ACCOUNTADMIN in the examples)
- [ ] Network access to the Snowflake registry (port 443)

## 1. Test the image locally (optional)

```bash
docker build -t interlock_images:latest .
docker run -p 8501:8501 \
  -e SNOWFLAKE_ACCOUNT=... -e SNOWFLAKE_USER=... -e SNOWFLAKE_PASSWORD=... \
  -e SNOWFLAKE_WAREHOUSE=... -e SNOWFLAKE_ROLE=... \
  interlock_images:latest
# http://localhost:8501
```

The app's Snowflake client reads these `SNOWFLAKE_*` variables when it is not running inside Snowflake.

## 2. Deploy

```bash
export SNOWFLAKE_PASSWORD="..."        # required, used for registry login
python deploy-app-package.py --connection <profile> --environment dev
```

The script creates the package database, schema and image repository, logs Docker in to the Snowflake registry, builds and pushes the image, then recreates the application and grants its app role to ACCOUNTADMIN.

| Setting | Flag / variable | Default |
|---|---|---|
| Connection profile | `--connection` / `SNOWFLAKE_CONNECTION` | `personal-testing` |
| Environment | `--environment` / `DEPLOY_ENV` | `dev` |
| Dockerfile | `--dockerfile` / `DOCKERFILE_PATH` | `Dockerfile` |

## What gets created

| Object | dev | prod |
|---|---|---|
| Database | `INTERLOCK_DEV_PKG` | `INTERLOCK_PKG` |
| Schema | `<database>.INTERLOCK_APP_SRC` | same |
| Image repository | `interlock_dev_images` | `interlock_images` |
| Application | `INTERLOCK_DEV` | `INTERLOCK` |

## Scope of the current image

The `Dockerfile` runs the **Streamlit** app (`interlock.py`) on port 8501. It does not build the React frontend or start the FastAPI service. Serving those from the container is not yet part of the deployment.

## Troubleshooting

| Issue | Fix |
|---|---|
| `docker: command not found` | Install Docker and restart your terminal |
| Registry authentication failed | Check `SNOWFLAKE_PASSWORD` and the profile's account/user |
| Docker build failed | Check `requirements.txt`; use `docker build --progress=plain` |
| Image push timeout | Retry; the first push is slow |
| Port 8501 in use | `docker run -p 8502:8501 ...` |
