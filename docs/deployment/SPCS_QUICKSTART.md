# SPCS Deployment Quick Start

## Pre-Flight Checklist

- [ ] Docker Desktop installed and running: `docker ps`
- [ ] Snowflake credentials configured: `~/.snowflake/config.toml`
- [ ] Account Admin role available
- [ ] Network access to Snowflake registry (usually port 443)

## 5-Minute Deployment

### 1. Test Docker Image Locally (3 min)

```bash
# Build image
docker build -t interlock_images:latest .

# Run and test
docker run -p 8501:8501 interlock_images:latest

# Visit http://localhost:8501
# Ctrl+C to stop
```

### 2. Deploy to Snowflake (2 min)

```bash
# Set password
export SNOWFLAKE_PASSWORD="your_snowflake_password"

# Deploy (always builds/pushes a Docker image via SPCS)
python deploy-app-package.py --connection personal-testing --environment dev
```

**That's it!** The script handles:
- Creating databases/schemas
- Building image
- Pushing to Snowflake registry
- Creating the Native App

## Common Commands

### Deploy with Custom Connection Profile

```bash
python deploy-app-package.py --connection prod-account --environment prod
```

### Deploy with Custom Dockerfile

```bash
python deploy-app-package.py --connection personal-testing --dockerfile custom.Dockerfile
```

### Check Docker Image

```bash
# List local images
docker images | grep interlock

# Check image size
docker image inspect interlock_images:latest

# Remove image to rebuild
docker rmi interlock_images:latest
```

## Troubleshooting Quick Fixes

| Issue | Fix |
|-------|-----|
| `docker: command not found` | Restart IDE/terminal after Docker install |
| `Registry authentication failed` | `export SNOWFLAKE_PASSWORD="..."`  |
| `Docker build failed` | Check `requirements.txt` dependencies |
| `Image push timeout` | Usually slow on first push, try again |
| Port 8501 already in use | `docker run -p 8502:8501 interlock_images:latest` |

## View Logs

### Docker Build Logs
```bash
docker build --progress=plain -t interlock_images:latest .
```

### Snowflake App Logs
```sql
SELECT * FROM INTERLOCK.LOGS 
WHERE TIMESTAMP > CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY TIMESTAMP DESC;
```

## What Gets Created

| Snowflake Object | `--environment prod` | `--environment dev` (default) |
|------------------|------|------|
| Database | `INTERLOCK_PKG` | `INTERLOCK_DEV_PKG` |
| Schema | `INTERLOCK_PKG.INTERLOCK_APP_SRC` | `INTERLOCK_DEV_PKG.INTERLOCK_APP_SRC` |
| Image Repository | `interlock_images` | `interlock_dev_images` |
| Application | `INTERLOCK` | `INTERLOCK_DEV` |

## Next Steps

See [SPCS_DEPLOYMENT_GUIDE.md](SPCS_DEPLOYMENT_GUIDE.md) for:
- Detailed architecture explanation
- Performance tuning
- Advanced customization
- Production best practices

## Environment Variables

The deployment script itself only reads these:

```bash
export SNOWFLAKE_PASSWORD="your_password"     # required, used for registry auth
export SNOWFLAKE_CONNECTION="personal-testing" # optional, defaults to --connection value
export DOCKERFILE_PATH="Dockerfile"            # optional
export DEPLOY_ENV="dev"                        # optional, "dev" or "prod"
```

Connection details (account, user, warehouse, role) come from the named profile in `~/.snowflake/config.toml`, not from individual `SNOWFLAKE_ACCOUNT`/`SNOWFLAKE_USER`/etc. environment variables.

## File Structure

```
interlock-database-governance/
├── Dockerfile              # Container definition
├── deploy-app-package.py   # SPCS deployment script
├── interlock.py            # Streamlit app entry point
├── requirements.txt        # Python dependencies
├── setup_script.sql        # Snowflake control-table setup
├── src/                    # Application code (incl. src/api/ FastAPI app)
├── pages/                  # Streamlit pages
├── frontend/                # React frontend
├── assets/                 # Static assets
├── .streamlit/config.toml  # Streamlit config
├── docs/deployment/SPCS_DEPLOYMENT_GUIDE.md   # Full documentation
└── docs/deployment/SPCS_QUICKSTART.md         # This file
```
