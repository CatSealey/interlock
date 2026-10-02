# Local Development with Snowflake Trial Account

This guide walks you through connecting the InterLock app to your Snowflake trial account for local testing and development.

## Prerequisites

1. **Snowflake Trial Account** - Create one at [snowflake.com/trial](https://snowflake.com/trial)
2. **Python 3.11+** installed locally
3. **Git** and the InterLock repository cloned

## Step 1: Get Your Snowflake Credentials

### Finding Your Account Identifier

1. Log in to your Snowflake account at https://app.snowflake.com
2. In the top-right corner, click on your name to open the menu
3. Look for your **Account Identifier** (format: `xy12345.us-east-1` or similar)
   - It's also shown in the browser URL: `https://xy12345.us-east-1.snowflakecomputing.com/...`

### Create a User (if needed)

The default user for trial accounts is usually `ACCOUNTADMIN`. You can use this user or create a new one:

```sql
-- Create a new user (optional)
CREATE USER interlock_user PASSWORD = 'YourSecurePassword123!';
GRANT ROLE ACCOUNTADMIN TO USER interlock_user;
```

## Step 2: Set Up Your Environment

### 1. Create a Python Virtual Environment

```bash
cd /path/to/interlock-database-governance
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env.local` file in your project root (this will be ignored by git):

```bash
# Snowflake Connection
export SNOWFLAKE_ACCOUNT=xy12345.us-east-1
export SNOWFLAKE_USER=ACCOUNTADMIN
export SNOWFLAKE_PASSWORD=your_password_here
export SNOWFLAKE_WAREHOUSE=COMPUTE_WH
export SNOWFLAKE_ROLE=ACCOUNTADMIN
```

Or add these to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export SNOWFLAKE_ACCOUNT="xy12345.us-east-1"
export SNOWFLAKE_USER="ACCOUNTADMIN"
export SNOWFLAKE_PASSWORD="your_password"
export SNOWFLAKE_WAREHOUSE="COMPUTE_WH"
export SNOWFLAKE_ROLE="ACCOUNTADMIN"
```

## Step 3: Set Up Snowflake Schema

Before running the app, create the required governance database and schema:

```bash
# Connect to your Snowflake account and run this SQL
snowsql -a xy12345.us-east-1 -u ACCOUNTADMIN -w COMPUTE_WH
```

Then in the SQL editor:

```sql
CREATE DATABASE IF NOT EXISTS GOVERNANCE_DB;
CREATE SCHEMA IF NOT EXISTS GOVERNANCE_DB.CONTROL_LAYER;

-- Grant permissions
GRANT ALL ON DATABASE GOVERNANCE_DB TO ROLE ACCOUNTADMIN;
GRANT ALL ON SCHEMA GOVERNANCE_DB.CONTROL_LAYER TO ROLE ACCOUNTADMIN;
```

## Step 4: Start the App

### With Snowflake Connection

```bash
source .venv/bin/activate
source .env.local  # Load environment variables (optional if already in shell)
streamlit run interlock.py
```

### With Mock Mode (No Snowflake Required)

If you just want to test the UI without a live connection:

```bash
source .venv/bin/activate
export MOCK_SNOWFLAKE=true
streamlit run interlock.py
```

## Step 5: Verify Connection

1. Open the app in your browser (default: http://localhost:8501)
2. Navigate to **Settings** (bottom left)
3. Check the **Snowflake Connection** section
4. If connected, you'll see your account and user information

## Troubleshooting

### "Missing credentials" Error

Ensure your environment variables are set correctly:

```bash
echo $SNOWFLAKE_ACCOUNT
echo $SNOWFLAKE_USER
```

If not set, reload your environment:

```bash
source ~/.bashrc  # or ~/.zshrc
```

### "Connection failed" Error

Common causes:

1. **Wrong account identifier format**
   - Correct: `xy12345.us-east-1`
   - Wrong: `xy12345` or `snowflake.com`

2. **Wrong password**
   - Verify your Snowflake password is correct
   - Trial accounts may have special password requirements

3. **Warehouse doesn't exist**
   - Trial accounts usually have `COMPUTE_WH` by default
   - Check in Snowflake UI → Admin → Warehouses

4. **IP restrictions**
   - Some enterprise accounts have IP whitelists
   - Contact your Snowflake admin to add your IP

### Test Connection Manually

Use `snowsql` to verify credentials work:

```bash
snowsql -a xy12345.us-east-1 -u ACCOUNTADMIN -pw 'your_password'
```

Or use Python directly:

```python
from snowflake.snowpark import Session

connection_params = {
    "account": "xy12345.us-east-1",
    "user": "ACCOUNTADMIN",
    "password": "your_password",
    "warehouse": "COMPUTE_WH",
}

session = Session.builder.configs(connection_params).create()
print(session.sql("SELECT CURRENT_USER()").collect())
session.close()
```

## Next Steps

Once connected:

1. **Create test data** - Use the Testing Dashboard page to generate sample data
2. **Explore RBAC features** - Test role creation and management
3. **Review logs** - Check the audit logs in your GOVERNANCE_DB
4. **Read the docs** - See [ARCHITECTURE.md](../ARCHITECTURE.md) for more details

## Security Best Practices

- **Never commit credentials** - Use environment variables or `.env.local` (which is in .gitignore)
- **Use a separate trial user** - Don't use your main account for testing
- **Rotate passwords** - Change trial account passwords periodically
- **Limit permissions** - Use a restricted role if possible

## Additional Resources

- [Snowflake Documentation](https://docs.snowflake.com)
- [Snowflake Python API](https://docs.snowflake.com/en/developer-guide/snowpark/python/index.html)
- [InterLock Architecture](../ARCHITECTURE.md)
