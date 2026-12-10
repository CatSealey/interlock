# InterLock SPCS Deployment Guide

How InterLock is deployed to Snowflake as a container-based Native App using Snowpark Container Services (SPCS). For the short version see [SPCS_QUICKSTART.md](SPCS_QUICKSTART.md); for pipeline deploys see [CI_CD_SETUP.md](CI_CD_SETUP.md).

> Snowflake is the only supported deployment target today. Databricks and other platforms are planned and will need their own deployment path ([ADDING_A_DATABASE_PROVIDER.md](../getting-started/ADDING_A_DATABASE_PROVIDER.md)).

## Prerequisites

- Docker (20.10+) installed and running
- Python 3.11+ with `snowflake-connector-python` (installed via `snowflake-snowpark-python` in `requirements.txt`)
- A named connection profile in `~/.snowflake/config.toml`:

  ```toml
  [personal-testing]
  account = "xy12345.us-east-1"
  user = "your_username"
  password = "your_password"
  warehouse = "COMPUTE_WH"
  role = "ACCOUNTADMIN"
  ```
- A role that can create databases and image repositories, in a region where SPCS image repositories are available

## What happens on deploy

```
Your machine                                  Snowflake account
────────────                                  ─────────────────
docker build  ──►  interlock image
docker push   ──────────────────────────►  Image repository
                                              <PKG>.INTERLOCK_APP_SRC.<repo>
                                                   │
                                      CREATE APPLICATION <APP>
                                      FROM APPLICATION PACKAGE <PKG>
                                      USING '@<PKG>.INTERLOCK_APP_SRC.<repo>'
```

`python deploy-app-package.py --connection <profile> --environment dev|prod` performs, in order:

1. Create the package database, the `INTERLOCK_APP_SRC` schema and the image repository, and look up the repository URL.
2. Read the current account and user, then log Docker in to the Snowflake registry using `SNOWFLAKE_PASSWORD`.
3. Build the image from the Dockerfile and push it to the repository.
4. Drop and recreate the application from the package.
5. Grant `INTERLOCK_APP_PUBLIC` to ACCOUNTADMIN.

| | dev | prod |
|---|---|---|
| Package database | `INTERLOCK_DEV_PKG` | `INTERLOCK_PKG` |
| Image repository | `interlock_dev_images` | `interlock_images` |
| Application | `INTERLOCK_DEV` | `INTERLOCK` |

Options: `--connection` (`SNOWFLAKE_CONNECTION`, default `personal-testing`), `--environment` (`DEPLOY_ENV`, default `dev`), `--dockerfile` (`DOCKERFILE_PATH`, default `Dockerfile`). `SNOWFLAKE_PASSWORD` must be set.

The deploy recreates the application each run, so redeploying replaces the installed app.

## The container image

The [Dockerfile](../../Dockerfile) is a `python:3.11-slim` image that installs `requirements.txt`, copies the repository and runs `streamlit run interlock.py` on port 8501 with a health check on `/_stcore/health`.

**Scope:** the image serves the Streamlit UI only. The FastAPI backend (`src/api/`) and the React frontend (`frontend/`) are not built or started in the container, so the React UI is not part of the SPCS deployment yet.

## Testing the image locally

```bash
docker build -t interlock_images:latest .
docker run -p 8501:8501 \
  -e SNOWFLAKE_ACCOUNT=... -e SNOWFLAKE_USER=... -e SNOWFLAKE_PASSWORD=... \
  -e SNOWFLAKE_WAREHOUSE=... -e SNOWFLAKE_ROLE=... \
  interlock_images:latest
```

Outside Snowflake the app's client reads the `SNOWFLAKE_*` variables (account, user, password, warehouse, database, schema, role). Inside the Native App it uses the active Snowflake session instead.

## After deploying

```sql
SHOW APPLICATIONS LIKE 'INTERLOCK%';
GRANT APPLICATION ROLE INTERLOCK.INTERLOCK_APP_PUBLIC TO ROLE analyst_role;  -- optional
```

Open the app from **Data Products → Apps** in Snowsight. To distribute beyond your account, create a private listing from the application package in the Snowflake UI.

## Troubleshooting

| Problem | Fix |
|---|---|
| Docker not found | Install Docker Desktop and restart the terminal |
| `SNOWFLAKE_PASSWORD environment variable not set` | `export SNOWFLAKE_PASSWORD=...` |
| Registry authentication failed | Check the password and the profile's account and user |
| Docker build failed | Run `docker build --progress=plain -t interlock_images:latest .` and check `requirements.txt` |
| Image push timeout | Retry (first push is slow); check `docker system df` for disk space |
| Port 8501 in use locally | `docker run -p 8502:8501 interlock_images:latest` |
| App won't start | Check the service logs in Snowsight for the application |

## References

- [Snowflake Native Apps](https://docs.snowflake.com/en/developer-guide/native-apps/overview)
- [Native Apps with SPCS](https://docs.snowflake.com/en/developer-guide/native-apps/native-apps-spcs)
