# InterLock SPCS Deployment Guide

This guide covers deploying InterLock as a Snowflake Native App using **SPCS** (Snowflake Pure Cloud Services) with Docker container images.

## Prerequisites

### Local Development
- **Docker**: Version 20.10+ ([Install Docker Desktop](https://www.docker.com/products/docker-desktop))
- **Snowflake CLI** or **Snowflake Connector for Python** (already in requirements.txt)
- **Python 3.11+**
- Active Snowflake account with ACCOUNTADMIN privileges

### Snowflake Configuration
- Image repository enabled in your Snowflake region
- Network policies configured (if applicable)
- User has CREATE DATABASE, CREATE IMAGE REPOSITORY privileges

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Your Development Machine                 │
├─────────────────────────────────────────────────────────────┤
│  1. Dockerfile                                              │
│  2. Python source (interlock.py, src/, pages/)              │
│  3. requirements.txt                                        │
│  4. Assets (.streamlit/, assets/)                           │
└──────────┬──────────────────────────────────────────────────┘
           │
           ├─ docker build ─► Docker Image: interlock_images:latest
           │
           └─ docker push ──► Snowflake Registry
                            (account.registry.snowflakecomputing.com)
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────┐
│           Snowflake Account (SPCS Environment)              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Database: INTERLOCK_PKG                                    │
│  Schema: INTERLOCK_APP_SRC                                  │
│  │                                                          │
│  ├─ Image Repository: interlock_images                      │
│  │  └─ Image: interlock_images:latest                       │
│  │                                                          │
│  └─ Application Package: INTERLOCK_PKG                      │
│     └─ Application: INTERLOCK (running image)               │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Step 1: Verify Docker Installation

```bash
docker --version
docker ps
```

If Docker is not running, start Docker Desktop.

## Step 2: Understand the Dockerfile

The included `Dockerfile` wraps your Streamlit app:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1
CMD ["streamlit", "run", "interlock.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**Key points:**
- Listens on `0.0.0.0:8501` (accessible from Snowflake SPCS)
- Includes health check for Snowflake orchestration
- Copies all source code and assets

## Step 3: Build and Test Locally

Before deploying to Snowflake, test the Docker image locally:

```bash
# Build image
docker build -t interlock_images:latest .

# Run locally
docker run -p 8501:8501 \
  -e SNOWFLAKE_ACCOUNT="xy12345.us-east-1" \
  -e SNOWFLAKE_USER="your_username" \
  -e SNOWFLAKE_PASSWORD="your_password" \
  interlock_images:latest

# Visit http://localhost:8501
```

To stop: `docker stop <container_id>`

## Step 4: Configure Snowflake Credentials

### Option A: Environment Variables (Recommended for CI/CD)

```bash
export SNOWFLAKE_ACCOUNT="xy12345.us-east-1"
export SNOWFLAKE_USER="your_username"
export SNOWFLAKE_PASSWORD="your_password"
export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
export SNOWFLAKE_ROLE="ACCOUNTADMIN"
```

### Option B: Config File

Edit `~/.snowflake/config.toml`:

```toml
[personal-testing]
account = "xy12345.us-east-1"
user = "your_username"
password = "your_password"
warehouse = "COMPUTE_WH"
role = "ACCOUNTADMIN"
```

## Step 5: Deploy to SPCS

### First Time Setup

Ensure Docker is authenticated with Snowflake registry:

```bash
# Set password as environment variable (required for registry auth)
export SNOWFLAKE_PASSWORD="your_snowflake_password"

# Run deployment (--environment defaults to "dev"; pass --environment prod for production)
python deploy-app-package.py --connection personal-testing --environment dev
```

The script will:
1. ✅ Create the package database (`INTERLOCK_DEV_PKG` for dev, `INTERLOCK_PKG` for prod)
2. ✅ Create the `INTERLOCK_APP_SRC` schema
3. ✅ Create the image repository (`interlock_dev_images` for dev, `interlock_images` for prod)
4. ✅ Authenticate Docker with Snowflake registry
5. ✅ Build Docker image
6. ✅ Push to Snowflake registry
7. ✅ Create the Native App (`INTERLOCK_DEV` for dev, `INTERLOCK` for prod) from the image
8. ✅ Grant necessary privileges

### Subsequent Deployments

For updates, just re-run:

```bash
export SNOWFLAKE_PASSWORD="your_password"
python deploy-app-package.py --connection personal-testing --environment dev
```

The script is idempotent—it will:
- Drop old app and recreate it
- Push new image version
- Maintain database/schema/repository

## Step 6: Access Your App

After successful deployment:

```sql
-- In Snowflake, view app installation
SELECT * FROM information_schema.applications WHERE NAME = 'INTERLOCK';

-- Grant to other users (optional)
GRANT APPLICATION ROLE INTERLOCK.INTERLOCK_APP_PUBLIC TO ROLE analyst_role;
```

The app is accessible through Snowflake's Native App interface.

## Troubleshooting

### Docker Build Fails

```
Error: Docker is not installed or not in PATH
```

**Solution:**
- Install Docker Desktop: https://www.docker.com/products/docker-desktop
- Restart terminal/IDE after installation
- Verify: `docker --version`

### Registry Authentication Fails

```
Error: Registry authentication failed
SNOWFLAKE_PASSWORD not set
```

**Solution:**
```bash
export SNOWFLAKE_PASSWORD="your_password"
python deploy-app-package.py --connection personal-testing --environment dev
```

### Image Push Timeout

```
Error: Docker push timed out
```

**Solution:**
- Check network connectivity
- Try again with longer timeout (may be slow on first push)
- Check Docker disk space: `docker system df`

### App Fails to Start

Check Snowflake app logs:

```sql
SELECT * FROM INTERLOCK.LOGS
WHERE TIMESTAMP > CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY TIMESTAMP DESC;
```

### Port Conflicts

If port 8501 is already in use locally:

```bash
# Find process using port 8501
lsof -i :8501

# Or use different port
docker run -p 8502:8501 interlock_images:latest
```

## Performance Tuning

### Image Size Optimization

To reduce image size (speeds up push/pull):

**Edit Dockerfile:**
```dockerfile
# Remove test dependencies
RUN pip install --no-cache-dir \
    --only-binary :all: \
    -r requirements.txt

# Use multi-stage build (advanced)
FROM python:3.11-slim as builder
# ... build stage ...

FROM python:3.11-slim
COPY --from=builder /app /app
```

### Network Optimization

For faster image push:
- Deploy from a machine in the same region as Snowflake account
- Use VPC endpoint if available
- Check network bandwidth: `docker push` should show ~50-100 MB/s on good connections

## Choosing an Environment

`deploy-app-package.py` always builds and pushes a Docker image through SPCS — there is no non-Docker/manifest-based mode. Use `--environment` to pick the target:

```bash
# Development app (INTERLOCK_DEV) — default
python deploy-app-package.py --connection personal-testing --environment dev

# Production app (INTERLOCK)
python deploy-app-package.py --connection prod-interlock --environment prod
```

## Advanced: Custom Dockerfile

To customize the deployment, edit `Dockerfile`:

```dockerfile
FROM python:3.11-slim

# Add system dependencies if needed
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Custom startup
CMD ["streamlit", "run", "interlock.py", "--server.port=8501"]
```

Then deploy:
```bash
python deploy-app-package.py --connection personal-testing --dockerfile Dockerfile
```

## Next Steps

1. **Monitor Deployment**: Check Snowflake app metrics
2. **Set Up Secrets**: Store sensitive config in Snowflake secrets
3. **Create Private Listing**: Use Snowflake UI to convert to Private Listing
4. **Share with Team**: Grant app roles to other users

## References

- [Snowflake Native Apps](https://docs.snowflake.com/en/developer-guide/native-apps/overview)
- [Snowflake Container Runtime (SPCS)](https://docs.snowflake.com/en/developer-guide/native-apps/native-apps-spcs)
- [Docker Documentation](https://docs.docker.com/get-started/)
- [Streamlit Production Guide](https://docs.streamlit.io/deployment)
