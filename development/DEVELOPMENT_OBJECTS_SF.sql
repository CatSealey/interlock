/*=============================================================================
  DEVELOPMENT_OBJECTS_SF.sql

  PURPOSE
  -------
  This script creates a full set of Snowflake objects and test scenarios so a
  developer can manually exercise every feature of InterLock in a real
  Snowflake DEV/TEST account:

    * RBAC                (role/database-role fixtures, drift scenarios)
    * Auth_Network         (Authentication Policies, Network Policies,
                             Identities, Network Explorer, Service Principals,
                             Sessions, Compliance, Audit)
    * Monitoring            (RBAC Drift, Task Monitoring, Alert Monitoring,
                             Data Ingestion, Trust Center, Access History,
                             Login History, Notifications, Config)

  !!  DO NOT RUN THIS AGAINST A PRODUCTION ACCOUNT  !!
  This script creates rogue roles, permissive network policies (including
  0.0.0.0/0), weak/legacy authentication policies, and deliberately broken
  tasks/pipes/alerts. All of that is intentional -- it exists to trip the
  detectors InterLock ships with. Every object created here is prefixed
  `DEV_TEST_` (or lives under the `ACCOUNT_ADMIN` database's `ACCESS_CONTROL`
  / `MONITORING` schemas using the naming convention InterLock's execution
  gateways already expect) so it can be identified and safely dropped later
  using the CLEANUP section at the bottom of this file.

  NAMING CONVENTIONS FOLLOWED (mined from Documentation/Archive/Monitoring
  and the src/infrastructure/databases/snowflake/*execution_gateway*.py
  files -- these are NOT invented, they are what the app's SQL literally
  references):
    - Control database/schema : INTERLOCK_DB.INTERLOCK_CONTROLS (all InterLock
      control tables -- see control_schema_spec.py). ACCOUNT_ADMIN.ACCESS_CONTROL
      / ACCOUNT_ADMIN.MONITORING hold demo fixture objects only, never control
      tables.
    - Alert log tables        : "<DOMAIN>__ALERT_LOG"
    - Views                   : "<DOMAIN>__<NOUN>"
    - Alerts                  : "<DOMAIN>__ALERT__<TYPE>"
    - Tasks                   : "TASK__<DESCRIPTION>"
    - Database roles          : "SC__<schema>" (schema-level), "DB__<database>" (db-level)
    - Account roles           : "<TRUST>__<ROLE>" e.g. DEV_TEST__ENGINEER
    - Network policy referenced by the 1-click "block IP" feature in
      snowflake_auth_network_execution_gateway.py : INTERLOCK_ACCOUNT_POLICY
    - Sensitive-objects control table expected by the monitoring gateway:
      INTERLOCK_DB.INTERLOCK_CONTROLS.SENSITIVE_OBJECTS (OBJECT_NAME, COLUMN_NAME, ...)
    - Managed-databases control table:
      INTERLOCK_DB.INTERLOCK_CONTROLS.MANAGED_DATABASES (DATABASE_NAME)

  EXECUTION ORDER SUMMARY
  ------------------------
    SECTION 0  Prerequisites: warehouse, test role, account-level grants
    SECTION 1  Control schemas & tables the app's execution gateways expect
    SECTION 2  RBAC test fixtures (roles, database roles, drift scenarios)
    SECTION 3  Auth_Network test fixtures (auth policies, network policies,
               service-principal users, break-glass admin)
    SECTION 4  Monitoring test fixtures
                4a Task DAG (with cascade failure)
                4b Alerts (working + broken)
                4c Snowpipe ingestion (working + broken)
                4d Access History / exfiltration heuristic data
                4e Login History (manual/CLI notes -- cannot be scripted)
                4f Notifications (manual/config notes)
    SECTION 5  Trust Center notes & a deliberately-flaggable CIS finding
    SECTION 6  Verification queries (read-only, safe to run any time)
    SECTION 7  CLEANUP (commented out by default -- opt in)

  Run each section top-to-bottom, in your own dev/test account, as a role
  with ACCOUNTADMIN (or SECURITYADMIN + SYSADMIN + relevant object owner
  privileges). Search for "MANUAL STEP" for anything that cannot be done
  from SQL alone.
=============================================================================*/


/*=============================================================================
  SECTION 0 -- PREREQUISITES
=============================================================================*/

use role ACCOUNTADMIN;

-- 0.1 A small warehouse dedicated to test/demo workloads (also matches the
--     CONFIG.md-documented convention of a dedicated XSMALL governance
--     warehouse, here named for this fixture set specifically).
create warehouse if not exists DEV_TEST_WH
    warehouse_size = 'XSMALL'
    auto_suspend   = 60
    auto_resume    = true
    initially_suspended = true
    comment = 'InterLock DEVELOPMENT_OBJECTS_SF.sql - test/demo warehouse. Safe to drop.';

-- 0.2 A warehouse matching the documented production convention, in case you
--     want objects that mirror CONFIG.md exactly (GOV_MONITORING_WH, XSMALL,
--     60s auto-suspend, ~100 credit/month budget in production). Optional --
--     comment out if you already use DEV_TEST_WH everywhere below.
create warehouse if not exists GOV_MONITORING_WH
    warehouse_size = 'XSMALL'
    auto_suspend   = 60
    auto_resume    = true
    initially_suspended = true
    comment = 'Mirrors documented CONFIG.md monitoring warehouse convention. Safe to drop.';

-- 0.3 A dedicated test role to own the fixtures (keeps ACCOUNTADMIN out of
--     day-to-day object ownership, matches the pattern of MONITORING_ADMIN /
--     ACCESS_CONTROL_ADMIN used in the archived reference scripts).
create role if not exists DEV_TEST_ADMIN
    comment = 'InterLock DEVELOPMENT_OBJECTS_SF.sql - owns all fixtures created by this script.';

grant role DEV_TEST_ADMIN to role SYSADMIN;

-- NOTE: GRANT ... TO USER requires a literal/bind-variable identifier, not a
-- direct function call, so CURRENT_USER() must be captured into a session
-- variable first (IDENTIFIER(current_user()) is a syntax error).
set cur_user = current_user();
grant role DEV_TEST_ADMIN to user identifier($cur_user);

grant usage on warehouse DEV_TEST_WH        to role DEV_TEST_ADMIN;
grant usage on warehouse GOV_MONITORING_WH  to role DEV_TEST_ADMIN;

-- 0.4 Account-level privileges the app needs. These are the same
--     prerequisites documented in MONITORING.md / AUTH_NETWORK_SECURITY.md.
--     Run these as ACCOUNTADMIN. If you skip 0.4b (Trust Center), the app
--     is expected to degrade gracefully (see SECTION 5) -- that fallback
--     path is itself something worth testing manually.

-- 0.4a Read access to the account usage / information schema views the
--      gateways query (ACCOUNT_USAGE requires the IMPORTED PRIVILEGES grant
--      on the SNOWFLAKE database, which ACCOUNTADMIN has by default; grant
--      a narrower path to DEV_TEST_ADMIN via the SNOWFLAKE database roles).
--      Some of these database roles are edition/feature-gated and may not
--      exist in every account -- each grant below is wrapped in a
--      Snowflake Scripting block so a missing role prints a warning and
--      lets the rest of this script keep running instead of halting the
--      whole "Run All" execution (which is what happened when
--      SNOWFLAKE.TRUST_CENTER_VIEWER didn't exist and stopped everything
--      after it).
execute immediate $$
begin
    grant database role SNOWFLAKE.OBJECT_VIEWER to role DEV_TEST_ADMIN;
    return 'granted OBJECT_VIEWER';
exception
    when other then
        return 'SKIPPED: SNOWFLAKE.OBJECT_VIEWER not available in this account/edition (' || sqlerrm || ')';
end;
$$;

execute immediate $$
begin
    grant database role SNOWFLAKE.USAGE_VIEWER to role DEV_TEST_ADMIN;
    return 'granted USAGE_VIEWER';
exception
    when other then
        return 'SKIPPED: SNOWFLAKE.USAGE_VIEWER not available in this account/edition (' || sqlerrm || ')';
end;
$$;

execute immediate $$
begin
    grant database role SNOWFLAKE.GOVERNANCE_VIEWER to role DEV_TEST_ADMIN;
    return 'granted GOVERNANCE_VIEWER';
exception
    when other then
        return 'SKIPPED: SNOWFLAKE.GOVERNANCE_VIEWER not available in this account/edition (' || sqlerrm || ')';
end;
$$;

-- 0.4b Trust Center. This database role only exists on accounts with Trust
--      Center enabled (Business Critical Edition or above, or opted in).
--      If it's unavailable, that IS the edge case InterLock is meant to
--      handle gracefully -- leave it ungranted and use the app to confirm
--      it shows clear setup instructions instead of crashing. Wrapped the
--      same way as 0.4a so this never blocks the rest of the script.
execute immediate $$
begin
    grant database role SNOWFLAKE.TRUST_CENTER_VIEWER to role DEV_TEST_ADMIN;
    return 'granted TRUST_CENTER_VIEWER';
exception
    when other then
        return 'SKIPPED: SNOWFLAKE.TRUST_CENTER_VIEWER not available in this account/edition (' || sqlerrm || '). This is expected on accounts without Trust Center enabled -- verify InterLock degrades gracefully instead of crashing (see SECTION 5).';
end;
$$;

-- 0.4c Roles needed to create/alter authentication & network policies and
--      manage users (mirrors what SECURITYADMIN normally holds).
grant role SECURITYADMIN to role DEV_TEST_ADMIN;
grant execute task, execute alert, execute managed task on account to role DEV_TEST_ADMIN;
grant create warehouse, create database, create role, create user on account to role DEV_TEST_ADMIN;

use role DEV_TEST_ADMIN;
use warehouse DEV_TEST_WH;


/*=============================================================================
  SECTION 1 -- CONTROL SCHEMAS & TABLES THE APP EXPECTS TO EXIST

  MANAGED_DATABASES and SENSITIVE_OBJECTS are InterLock's own control-layer
  tables and live under INTERLOCK_DB.INTERLOCK_CONTROLS, alongside every
  other control table declared in
  src/infrastructure/persistence/control_schema_spec.py (the single source
  of truth for this schema -- kept here in sync, not duplicated ad hoc).
  ACCOUNT_ADMIN.MONITORING remains for the demo alert-log sink tables below,
  which are DEV_TEST_ fixtures only, not control tables the app depends on.
=============================================================================*/

-- INTERLOCK_DB may already exist in the account, owned by another role, in
-- which case DEV_TEST_ADMIN has no privileges on it ("Your primary role
-- DEV_TEST_ADMIN must have CREATE SCHEMA granted on DATABASE INTERLOCK_DB").
-- Create/own it as ACCOUNTADMIN and grant DEV_TEST_ADMIN what it needs; the
-- grants are idempotent and harmless if DEV_TEST_ADMIN already owns it.
use role ACCOUNTADMIN;

create database if not exists INTERLOCK_DB
    comment = 'InterLock control database -- see src/infrastructure/persistence/control_schema.py.';

create schema if not exists INTERLOCK_DB.INTERLOCK_CONTROLS
    comment = 'Control-layer tables read/written by InterLock repositories and gateways. Schema declared in control_schema_spec.py.';

grant usage, create schema on database INTERLOCK_DB to role DEV_TEST_ADMIN;
grant usage, create table, create task on schema INTERLOCK_DB.INTERLOCK_CONTROLS to role DEV_TEST_ADMIN;

use role DEV_TEST_ADMIN;

create database if not exists ACCOUNT_ADMIN
    comment = 'InterLock DEVELOPMENT_OBJECTS_SF.sql - demo fixture namespace (auth/network policy demo objects, alert-log sinks). Not used for control tables.';

create schema if not exists ACCOUNT_ADMIN.ACCESS_CONTROL
    comment = 'Demo fixture namespace for RBAC auth/network objects (e.g. the stale-role marker tag, weak password policy demo).';

create schema if not exists ACCOUNT_ADMIN.MONITORING
    comment = 'Alert logs, views, tasks, and alerts consumed by the Monitoring tabs.';

use schema INTERLOCK_DB.INTERLOCK_CONTROLS;

-- 1.1 MANAGED_DATABASES -- the set of databases InterLock is allowed to
--     reconcile RBAC against. The gateway selects DATABASE_NAME from here.
create or replace table "MANAGED_DATABASES" (
    "DATABASE_NAME" varchar
)
comment = 'Databases InterLock manages/reconciles RBAC drift against.';

insert into "MANAGED_DATABASES" ("DATABASE_NAME") values
    ('DEV_TEST_DB'),
    ('DEV_TEST_DATA_LAKE');

-- 1.2 SENSITIVE_OBJECTS -- feeds the exfiltration / sensitive-access
--     heuristics (Access History monitoring) and RBAC's "sensitive object
--     access" reporting. Column layout matches the SENSITIVE_OBJECTS
--     TableSpec in control_schema_spec.py -- the live monitoring gateway
--     selects OBJECT_NAME, COLUMN_NAME, so both are included.
create or replace table "SENSITIVE_OBJECTS" (
    "RECORD_ID"      varchar not null default uuid_string(),
    "DATABASE_NAME"  varchar not null,
    "SCHEMA_NAME"    varchar not null,
    "OBJECT_NAME"    varchar,              -- null = whole schema is sensitive
    "COLUMN_NAME"    varchar,              -- null = whole object is sensitive
    "OBJECT_TYPE"    varchar default 'TABLE',
    "SENSITIVITY"    varchar,              -- 'PII' | 'CONFIDENTIAL' | 'FINANCIAL' | 'RESTRICTED'
    "REASON"         varchar,
    "CREATED_AT"     timestamp_ntz default current_timestamp()
)
comment = 'Objects/columns flagged sensitive for Access History / exfiltration monitoring.';

grant select on table "SENSITIVE_OBJECTS" to role DEV_TEST_ADMIN;
grant select on table "MANAGED_DATABASES" to role DEV_TEST_ADMIN;

use schema ACCOUNT_ADMIN.MONITORING;

-- 1.3 Domain alert-log tables (one per pillar) -- pattern "<DOMAIN>__ALERT_LOG"
create or replace table "RBAC__ALERT_LOG" (
    "EVENT_TIMESTAMP_UTC"   timestamp_ntz,
    "EVENT_CATEGORY"        varchar,
    "EVENT_SQL"             varchar,
    "DATABASE_NAME"         varchar,
    "SCHEMA_NAME"           varchar,
    "DATABASE_ROLE_NAME"    varchar,
    "ACCOUNT_ROLE"          varchar,
    "ACCESS_LEVEL"          varchar,
    "MESSAGE"               varchar,
    "EVENT_DETAILS"         variant
)
copy grants
comment = 'RBAC Drift alert log.';

create or replace table "TRUST_CENTER__ALERT_LOG" (
    "EVENT_TIMESTAMP_UTC"        timestamp_ntz,
    "EVENT_CATEGORY"             varchar,
    "EVENT_SQL"                  varchar,
    "SCANNER_ID"                 varchar,
    "SCANNER_PACKAGE_NAME"       varchar,
    "SCANNER_NAME"               varchar,
    "SCANNER_SHORT_DESCRIPTION"  varchar,
    "EVENT_DETAILS"              variant
)
copy grants
comment = 'Trust Center findings alert log.';

create or replace table "TASK__ALERT_LOG" (
    "EVENT_TIMESTAMP_UTC" timestamp_ntz,
    "EVENT_CATEGORY"      varchar,
    "TASK_NAME"           varchar,
    "GRAPH_RUN_GROUP_ID"  varchar,
    "STATE"               varchar,
    "ERROR_CODE"          varchar,
    "ERROR_MESSAGE"       varchar,
    "MESSAGE"             varchar,
    "EVENT_DETAILS"       variant
)
copy grants
comment = 'Task Monitoring alert log (failures / DAG cascade skips).';

create or replace table "INGESTION__ALERT_LOG" (
    "EVENT_TIMESTAMP_UTC" timestamp_ntz,
    "EVENT_CATEGORY"      varchar,
    "PIPE_NAME"           varchar,
    "FILE_NAME"           varchar,
    "STATUS"              varchar,
    "ERROR_MESSAGE"       varchar,
    "MESSAGE"             varchar,
    "EVENT_DETAILS"       variant
)
copy grants
comment = 'Data Ingestion (Snowpipe/COPY) alert log.';

-- 1.4 ACCESS_HISTORY__PERSISTENT -- long-term snapshot of ACCOUNT_USAGE.
--     ACCESS_HISTORY (which only retains up to 365 days). Watermarked
--     nightly load pattern taken from the archived reference script.
create or replace table "ACCESS_HISTORY__PERSISTENT" (
    "QUERY_ID"                    varchar,
    "QUERY_START_TIME"            timestamp_ltz,
    "USER_NAME"                   varchar,
    "DIRECT_OBJECTS_ACCESSED"     variant,
    "BASE_OBJECTS_ACCESSED"       variant,
    "OBJECTS_MODIFIED"            variant,
    "OBJECT_MODIFIED_BY_DDL"      variant,
    "POLICIES_REFERENCED"         variant,
    "PARENT_QUERY_ID"             varchar,
    "ROOT_QUERY_ID"               varchar,
    "EVENT_SOURCE"                varchar,
    "ADDITIONAL_PROPERTIES"       variant,
    "_SNAPSHOT_INSERTED_AT"       timestamp_ltz default current_timestamp()
)
comment = 'Long-term persisted copy of ACCOUNT_USAGE.ACCESS_HISTORY (365-day source retention).';

-- 1.5 Nightly snapshot task, watermarked, with a 3-hour ACCOUNT_USAGE
--     ingestion-lag guard (ACCOUNT_USAGE views are not real-time).
create or replace task "TASK__SNAPSHOT_ACCESS_HISTORY"
    warehouse = DEV_TEST_WH
    schedule  = 'USING CRON 0 2 * * * UTC'
    comment   = 'Nightly watermarked snapshot of ACCOUNT_USAGE.ACCESS_HISTORY into ACCESS_HISTORY__PERSISTENT.'
as
    insert into "ACCESS_HISTORY__PERSISTENT"
        (query_id, query_start_time, user_name, direct_objects_accessed,
         base_objects_accessed, objects_modified, object_modified_by_ddl,
         policies_referenced, parent_query_id, root_query_id, event_source,
         additional_properties)
    select
        query_id, query_start_time, user_name, direct_objects_accessed,
        base_objects_accessed, objects_modified, object_modified_by_ddl,
        policies_referenced, parent_query_id, root_query_id, event_source,
        additional_properties
    from snowflake.account_usage.access_history
    where query_start_time >= (
            select coalesce(max("QUERY_START_TIME"), '2000-01-01'::timestamp_ltz)
            from "ACCESS_HISTORY__PERSISTENT"
          )
      and query_start_time < dateadd(hour, -3, current_timestamp());

-- Leave suspended until you actually want it running on a schedule.
-- alter task "TASK__SNAPSHOT_ACCESS_HISTORY" resume;


/*=============================================================================
  SECTION 2 -- RBAC TEST FIXTURES

  Goal: give the RBAC Drift reconciliation engine (src/domain/rbac/
  reconciliation.py) a realistic mix of aligned, missing, and rogue roles,
  plus manual out-of-band grants and hierarchy changes matching the exact
  finding types documented in RBAC_DRIFT.md (Out-of-Band Grant, Direct Role
  Grant, Hierarchy Change).
=============================================================================*/

use role DEV_TEST_ADMIN;

-- 2.1 A managed database + schema for the RBAC fixtures to sit under.
create database if not exists DEV_TEST_DB
    comment = 'InterLock DEVELOPMENT_OBJECTS_SF.sql - RBAC/Monitoring fixture database. Safe to drop.';

create schema if not exists DEV_TEST_DB.SALES
    comment = 'Fixture schema used to demo schema-level (SC__) and db-level (DB__) database roles.';

create table if not exists DEV_TEST_DB.SALES.PAYOUTS (
    payout_id number,
    account_id number,
    amount     number(18,2),
    paid_at    timestamp_ntz
)
comment = 'Fixture "sensitive-ish" table used for the Out-of-Band Grant drift example in RBAC_DRIFT.md.';

insert into DEV_TEST_DB.SALES.PAYOUTS (payout_id, account_id, amount, paid_at)
select seq4(), uniform(1, 500, random()), uniform(10, 5000, random())::number(18,2), dateadd(day, -uniform(0,120,random()), current_timestamp())
from table(generator(rowcount => 500));

-- 2.2 Database roles following the SC__ / DB__ convention the monitoring
--     gateway's get_database_roles() expects to discover via
--     `SHOW DATABASE ROLES IN ACCOUNT`.
create database role if not exists DEV_TEST_DB."DB__DEV_TEST_DB"
    comment = 'Database-level role. Matches DB__<database> naming convention expected by SC__/DB__ drift discovery.';

create database role if not exists DEV_TEST_DB."SC__SALES"
    comment = 'Schema-level role. Matches SC__<schema> naming convention expected by SC__/DB__ drift discovery.';

grant usage on database DEV_TEST_DB to database role DEV_TEST_DB."DB__DEV_TEST_DB";
grant usage on schema DEV_TEST_DB.SALES to database role DEV_TEST_DB."SC__SALES";
grant select on table DEV_TEST_DB.SALES.PAYOUTS to database role DEV_TEST_DB."SC__SALES";
grant database role DEV_TEST_DB."SC__SALES" to database role DEV_TEST_DB."DB__DEV_TEST_DB";

-- Bridge: database roles cannot be granted directly to users, only to
-- account roles or other database roles (same pattern the RBAC gateway
-- itself uses when it builds GRANT statements).
create role if not exists "DEV_TEST__ENGINEER"
    comment = 'Trust-prefixed account role, matches <TRUST>__<ROLE> convention (e.g. GSTT__ENGINEER in production).';
grant database role DEV_TEST_DB."DB__DEV_TEST_DB" to role "DEV_TEST__ENGINEER";
grant role "DEV_TEST__ENGINEER" to role DEV_TEST_ADMIN;

-- 2.3 "Aligned" role -- exists in both the control layer (imagine this row
--     also exists in InterLock's control DB) and in Snowflake. Nothing
--     further to do; DEV_TEST__ENGINEER above already plays this part.

-- 2.4 "Missing" role scenario -- register a role in InterLock's UI/control
--     layer that you deliberately do NOT create in Snowflake, e.g.
--     "DEV_TEST__COMPLIANCE_OFFICER". (No SQL needed here -- the absence
--     IS the fixture. Add the role definition in the InterLock app only.)

-- 2.5 "Rogue role" scenario -- created directly in Snowflake, bypassing
--     InterLock entirely, so reconciliation.py's check_drift() should
--     report it as rogue (deployed but not in the control layer).
create role if not exists "DEV_TEST__ROGUE_ADMIN"
    comment = 'Deliberately created OUTSIDE InterLock to trigger RBAC Drift "rogue role" detection.';
grant role "DEV_TEST__ROGUE_ADMIN" to role DEV_TEST_ADMIN;

-- 2.6 "Out-of-Band Grant" scenario (RBAC_DRIFT.md CRITICAL example:
--     "+ GRANT DROP ON TABLE PAYOUTS"). NOTE: DROP is not a standalone
--     grantable table privilege in Snowflake (only OWNERSHIP confers the
--     ability to drop an object) -- the doc's example is illustrative
--     shorthand, not literal syntax. ALL PRIVILEGES is used here instead as
--     a real, grantable, equally dangerous excessive-privilege example of
--     the same "out-of-band grant bypassing InterLock's managed path"
--     scenario.
grant all privileges on table DEV_TEST_DB.SALES.PAYOUTS to role "DEV_TEST__ROGUE_ADMIN";

-- 2.7 "Direct Role Grant" scenario (RBAC_DRIFT.md HIGH example:
--     "ROLE_FINANCE_MGR assigned to USER_J_DOE"). Create a demo user and
--     grant a role to them directly rather than through InterLock.
create user if not exists "DEV_TEST_USER_JDOE"
    -- No PASSWORD set (omitted rather than passed as NULL, which risks a
    -- type error since PASSWORD expects a string literal) -- this user is
    -- only needed to exist for the grant, not to log in.
    must_change_password = false
    default_role = "DEV_TEST__ENGINEER"
    comment = 'Fixture user for the Direct Role Grant RBAC drift scenario.';
grant role "DEV_TEST__ENGINEER" to user "DEV_TEST_USER_JDOE";

-- 2.8 "Hierarchy Change" scenario (RBAC_DRIFT.md MEDIUM example:
--     "ROLE_STAGING granted to ROLE_ANALYTICS"). Create two roles where the
--     hierarchy is later mutated out-of-band.
create role if not exists "DEV_TEST__ANALYST";
create role if not exists "DEV_TEST__STAGING";
grant role "DEV_TEST__ANALYST" to role DEV_TEST_ADMIN;
grant role "DEV_TEST__STAGING" to role DEV_TEST_ADMIN;
-- Run the next line AFTER InterLock has scanned the baseline, to simulate
-- someone manually changing the hierarchy post-scan:
-- grant role "DEV_TEST__STAGING" to role "DEV_TEST__ANALYST";

-- 2.9 "Naming convention violation" / convention bleed -- a role that does
--     not follow the <TRUST>__<ROLE> or SC__/DB__ pattern at all.
create role if not exists "SalesTeamAccessRole_FINAL_v2"
    comment = 'Deliberately violates naming convention to test convention-bleed detection.';
grant role "SalesTeamAccessRole_FINAL_v2" to role DEV_TEST_ADMIN;

-- 2.10 "Stale role" scenario -- Snowflake does not let you backdate
--      CREATED_ON, so true 90+ day staleness cannot be created by SQL on a
--      brand new object. Two options:
--        (a) Tag the role now and manually re-check after 90+ days, or
--        (b) if you have an existing account role that has genuinely not
--            been granted/used in 90+ days, add it to MANAGED_DATABASES /
--            InterLock's control layer and use IT as the stale-role demo.
--      MANUAL STEP: the ALTER TAG below is a marker only; it does not
--      change CREATED_ON. True staleness testing requires either (a)
--      waiting, or (b) pointing InterLock at a genuinely old, unused role
--      already in your account.
create tag if not exists ACCOUNT_ADMIN.ACCESS_CONTROL.DEV_TEST_STALE_MARKER
    comment = 'Marker tag only -- cannot backdate CREATED_ON. See comment above.';
alter role "SalesTeamAccessRole_FINAL_v2" set tag ACCOUNT_ADMIN.ACCESS_CONTROL.DEV_TEST_STALE_MARKER = 'simulated-stale-role';


/*=============================================================================
  SECTION 3 -- AUTH_NETWORK TEST FIXTURES
=============================================================================*/

use role DEV_TEST_ADMIN;

-- 3.1 Authentication Policies -- tiers documented in AUTH_POLICIES.md.

-- Human Standard: SSO/OAuth, optional MFA, 4-hour session timeout equivalent
-- (client timeout settings are enforced via network policy / session policy
-- in real accounts; MFA enrollment enforcement shown here).
create authentication policy if not exists DEV_TEST_HUMAN_STANDARD_POL
    authentication_methods = ('PASSWORD','SAML','OAUTH')
    mfa_enrollment = 'OPTIONAL'
    comment = 'Human Standard tier per AUTH_POLICIES.md: SSO/OAuth, optional MFA.';

-- Human Admin: password + mandatory MFA, tightest policy.
-- NOTE: MFA_AUTHENTICATION_METHODS is not a valid CREATE AUTHENTICATION
-- POLICY property -- AUTHENTICATION_METHODS + MFA_ENROLLMENT = 'REQUIRED'
-- is sufficient to express "password auth, MFA mandatory".
create authentication policy if not exists DEV_TEST_HUMAN_ADMIN_POL
    authentication_methods = ('PASSWORD')
    mfa_enrollment = 'REQUIRED'
    comment = 'Human Admin tier per AUTH_POLICIES.md: mandatory MFA for privileged humans.';

-- Service Principal: key-pair / PAT only, passwords explicitly excluded --
-- this is the STRICT policy; pair it with the "legacy" one below to
-- demonstrate the "service principal using password auth" violation.
create authentication policy if not exists DEV_TEST_SERVICE_PRINCIPAL_POL
    authentication_methods = ('KEYPAIR')
    client_types = ('SNOWFLAKE_CLI','DRIVERS')
    comment = 'Service Principal tier per AUTH_POLICIES.md: key-pair/PAT only, no passwords.';

-- Service Principal Legacy: still allows PASSWORD -- attaching this to a
-- service account is exactly the "service principal using password auth"
-- scenario Compliance/Audit should flag.
create authentication policy if not exists DEV_TEST_SERVICE_PRINCIPAL_LEGACY_POL
    authentication_methods = ('PASSWORD','KEYPAIR')
    comment = 'Legacy tier that still permits PASSWORD auth for service principals -- intentionally weak, used to trigger compliance findings. Sunset target: 30 days (Grace Period).';

-- 3.2 Network Policies -- CIDR risk tiers per NETWORK.md
--     (/32 = pinpoint/low, /24 = office subnet, /16+ = HIGH RISK).

-- Narrow, low-risk allow-list (single host).
create network policy if not exists DEV_TEST_NARROW_POLICY
    allowed_ip_list = ('203.0.113.10/32')
    comment = 'Pinpoint /32 allow rule -- low risk example for CIDR risk scoring.';

-- Broad, high-risk allow-list (a /16).
create network policy if not exists DEV_TEST_BROAD_POLICY
    allowed_ip_list = ('198.51.100.0/16')
    comment = 'Broad /16 allow rule -- HIGH RISK example for CIDR risk scoring per NETWORK.md.';

-- Critical: unrestricted network access. This is the AUDIT.md / TRUST_CENTER.md
-- "unrestricted network policy IP" CRITICAL example and NETWORK.md's
-- "0.0.0.0/0 flagged HIGH risk" scenario.
create network policy if not exists DEV_TEST_UNRESTRICTED_POLICY
    allowed_ip_list = ('0.0.0.0/0')
    comment = 'DELIBERATELY UNSAFE: allows all IPs. Used to trigger the CRITICAL 0.0.0.0/0 drift/alert scenario. Never attach this to a real account/user outside of testing.';

-- The literal network policy name InterLock's execution gateway targets
-- for its 1-click "block this IP" action
-- (ALTER NETWORK POLICY INTERLOCK_ACCOUNT_POLICY ADD BLOCKED_IP_LIST = (...)).
-- Create it so that feature has something real to modify.
-- NOTE: an empty BLOCKED_IP_LIST = () is not valid Snowflake syntax (it
-- confuses the parser into misreading the next clause) -- omitting the
-- property entirely defaults to an empty blocked list anyway, which is
-- what we want here (nothing blocked yet; the app's "block IP" action adds
-- to this list during testing).
create network policy if not exists INTERLOCK_ACCOUNT_POLICY
    allowed_ip_list = ('0.0.0.0/0')
    comment = 'Policy name referenced literally by snowflake_auth_network_execution_gateway.py for the Network Explorer "block IP" action. Starts permissive so there is something to narrow/block during testing.';

-- Example demo policy names referenced in NETWORK.md for realism:
create network policy if not exists CORP_DEFAULT_POLICY
    allowed_ip_list = ('203.0.113.0/24')
    comment = 'Example corporate office subnet policy referenced in NETWORK.md.';

create network policy if not exists SERVICE_ACCT_POLICY
    allowed_ip_list = ('203.0.113.50/32')
    comment = 'Example service-account policy referenced in NETWORK.md.';

create network policy if not exists VENDOR_POLICY
    allowed_ip_list = ('192.0.2.0/24')
    comment = 'Example vendor-integration policy referenced in NETWORK.md. Consider tagging owner/purpose to avoid auto-purge of infrequently used vendor IPs (documented edge case).';

-- 3.3 Service Principal users.

-- 3.3a A compliant service principal using key-pair auth (RSA_PUBLIC_KEY).
--      Generate a real key pair locally, e.g.:
--        openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out rsa_key.p8 -nocrypt
--        openssl rsa -in rsa_key.p8 -pubout -out rsa_key.pub
--      then paste the public key body (no header/footer, no line breaks) below.
create user if not exists DEV_TEST_SVC_COMPLIANT
    type = SERVICE
    comment = 'Compliant service principal: key-pair auth only, rotated recently (<90 days).'
    -- rsa_public_key = '<PASTE PUBLIC KEY HERE>'
    ;
-- Wrapped in a scripting block: only one AUTHENTICATION POLICY may be
-- attached to a user at a time, and this needs to be safe to re-run
-- without halting the rest of the script if the attach fails for any
-- account-specific reason (ownership, grant, or policy-state issue).
execute immediate $$
begin
    alter user DEV_TEST_SVC_COMPLIANT unset authentication policy;
    alter user DEV_TEST_SVC_COMPLIANT set authentication policy DEV_TEST_SERVICE_PRINCIPAL_POL;
    return 'attached DEV_TEST_SERVICE_PRINCIPAL_POL to DEV_TEST_SVC_COMPLIANT';
exception
    when other then
        return 'SKIPPED: could not attach DEV_TEST_SERVICE_PRINCIPAL_POL to DEV_TEST_SVC_COMPLIANT (' || sqlerrm || ')';
end;
$$;

-- 3.3b A non-compliant service principal still using password auth --
--      triggers the "service principal using password auth" finding.
--      NOTE: TYPE = SERVICE strictly disallows password authentication in
--      Snowflake (key-pair only) -- CREATE USER would fail. TYPE =
--      LEGACY_SERVICE is the correct type for a service account that still
--      permits password auth during migration, which is exactly the
--      non-compliant scenario this fixture needs to represent.
create user if not exists DEV_TEST_SVC_LEGACY_PASSWORD
    type = LEGACY_SERVICE
    password = 'ChangeMe123!TemporaryDevOnly'
    must_change_password = false
    comment = 'Non-compliant service principal (LEGACY_SERVICE) still on password auth -- should be flagged by Compliance.';
execute immediate $$
begin
    alter user DEV_TEST_SVC_LEGACY_PASSWORD unset authentication policy;
    alter user DEV_TEST_SVC_LEGACY_PASSWORD set authentication policy DEV_TEST_SERVICE_PRINCIPAL_LEGACY_POL;
    return 'attached DEV_TEST_SERVICE_PRINCIPAL_LEGACY_POL to DEV_TEST_SVC_LEGACY_PASSWORD';
exception
    when other then
        return 'SKIPPED: could not attach DEV_TEST_SERVICE_PRINCIPAL_LEGACY_POL to DEV_TEST_SVC_LEGACY_PASSWORD (' || sqlerrm || ')';
end;
$$;

-- 3.3c Simulating an "unrotated key >90 days" finding.
--      MANUAL STEP / LIMITATION: Snowflake does not let you backdate a key's
--      creation/rotation timestamp. To genuinely test the >90-day rotation
--      alert you must either:
--        (a) set a real key today via `ALTER USER DEV_TEST_SVC_COMPLIANT
--            SET RSA_PUBLIC_KEY = '...'` and wait 90+ days, or
--        (b) point InterLock at a real, pre-existing service account in
--            your account whose key genuinely has not rotated in 90+ days.
--      As a placeholder, tag the user so it is easy to find in the UI:
alter user DEV_TEST_SVC_COMPLIANT set comment =
    'Key-rotation test fixture. Simulate overdue rotation by NOT rotating this key and revisiting after 90+ days; see AUTH_POLICIES.md / SERVICE_PRINCIPAL.md thresholds (90-day overdue, 30/14/1-day pre-expiry alerts).';

-- 3.3d Dual-key rotation demo (RSA_PUBLIC_KEY / RSA_PUBLIC_KEY_2), matching
--      the exact rotation mechanism used by the auth/network gateway.
-- alter user DEV_TEST_SVC_COMPLIANT set rsa_public_key_2 = '<PASTE NEW PUBLIC KEY>';
-- -- once callers have migrated to the new key:
-- alter user DEV_TEST_SVC_COMPLIANT unset rsa_public_key;
-- alter user DEV_TEST_SVC_COMPLIANT set rsa_public_key = rsa_public_key_2;
-- alter user DEV_TEST_SVC_COMPLIANT unset rsa_public_key_2;

-- 3.4 Break-glass admin user WITHOUT MFA enforced -- Human Admin policy
--     violation example for Compliance/Audit.
create user if not exists DEV_TEST_BREAK_GLASS_ADMIN
    password = 'ChangeMe123!TemporaryDevOnly'
    must_change_password = true
    default_role = "DEV_TEST__ROGUE_ADMIN"
    comment = 'Break-glass admin account intentionally left without MFA policy attached -- should be flagged by Compliance as an admin-without-MFA violation.';
grant role "DEV_TEST__ROGUE_ADMIN" to user DEV_TEST_BREAK_GLASS_ADMIN;
-- Deliberately NOT attaching DEV_TEST_HUMAN_ADMIN_POL here -- that omission
-- is the fixture. To "fix" it during testing:
-- alter user DEV_TEST_BREAK_GLASS_ADMIN set authentication policy DEV_TEST_HUMAN_ADMIN_POL;

-- 3.5 A "normal" compliant admin for side-by-side comparison in the UI.
create user if not exists DEV_TEST_COMPLIANT_ADMIN
    password = 'ChangeMe123!TemporaryDevOnly'
    must_change_password = true
    default_role = "DEV_TEST__ENGINEER"
    comment = 'Compliant admin-tier user with the Human Admin auth policy correctly attached.';
execute immediate $$
begin
    alter user DEV_TEST_COMPLIANT_ADMIN unset authentication policy;
    alter user DEV_TEST_COMPLIANT_ADMIN set authentication policy DEV_TEST_HUMAN_ADMIN_POL;
    return 'attached DEV_TEST_HUMAN_ADMIN_POL to DEV_TEST_COMPLIANT_ADMIN';
exception
    when other then
        return 'SKIPPED: could not attach DEV_TEST_HUMAN_ADMIN_POL to DEV_TEST_COMPLIANT_ADMIN (' || sqlerrm || ')';
end;
$$;
grant role "DEV_TEST__ENGINEER" to user DEV_TEST_COMPLIANT_ADMIN;

-- 3.6 Attach network policies to a couple of the users above so Network
--     Explorer / Identities has real linkage data to show.
alter user DEV_TEST_SVC_LEGACY_PASSWORD set network_policy = DEV_TEST_BROAD_POLICY;
alter user DEV_TEST_COMPLIANT_ADMIN     set network_policy = CORP_DEFAULT_POLICY;

-- MANUAL STEP: Sessions monitoring reads SNOWFLAKE.ACCOUNT_USAGE.SESSIONS,
-- which only reflects real login sessions. To populate it, actually connect
-- as DEV_TEST_COMPLIANT_ADMIN / DEV_TEST_SVC_COMPLIANT via SnowSQL, the
-- Snowflake CLI, or a driver, and leave the session open for a few minutes.
-- SYSTEM$ABORT_SESSION(<session_id>) (used by the app's "kill session"
-- action) can then be tested against that live session.


/*=============================================================================
  SECTION 4 -- MONITORING TEST FIXTURES
=============================================================================*/

use role DEV_TEST_ADMIN;
use database DEV_TEST_DB;
use schema SALES;

/*-----------------------------------------------------------------------------
  4a. TASK DAG -- parent -> children, one child deliberately fails, to
      exercise Task Monitoring's failure detection and DAG-cascade-skip
      logic (correlated via GRAPH_RUN_GROUP_ID in ACCOUNT_USAGE.TASK_HISTORY).
-----------------------------------------------------------------------------*/

create table if not exists DEV_TEST_DB.SALES.TASK_DAG_LOG (
    step        varchar,
    ran_at      timestamp_ntz default current_timestamp()
);

-- Root/parent task.
create or replace task DEV_TEST_DB.SALES."TASK__DAG_ROOT"
    warehouse = DEV_TEST_WH
    schedule  = 'USING CRON 0 * * * * UTC'
    comment   = 'DAG root task for Task Monitoring fixtures. Suspended by default -- use EXECUTE TASK to run on demand.'
as
    insert into DEV_TEST_DB.SALES.TASK_DAG_LOG (step) values ('root');

-- Child 1: succeeds.
-- NOTE: AFTER is a predecessor clause, not a property = value pair (unlike
-- WAREHOUSE/SCHEDULE/COMMENT above) -- no "=" sign. It must also come
-- AFTER (no pun intended) all property = value clauses like COMMENT, since
-- AFTER/WHEN are positional clauses that sit right before AS -- putting
-- COMMENT below AFTER breaks the grammar.
create or replace task DEV_TEST_DB.SALES."TASK__DAG_CHILD_OK"
    warehouse = DEV_TEST_WH
    comment   = 'DAG child task that always succeeds -- baseline comparison for cascade testing.'
    after DEV_TEST_DB.SALES."TASK__DAG_ROOT"
as
    insert into DEV_TEST_DB.SALES.TASK_DAG_LOG (step) values ('child_ok');

-- Child 2: deliberately fails (division by zero) -- this should mark the
-- task FAILED in TASK_HISTORY and, if it has downstream children of its
-- own, cause them to be SKIPPED, which is exactly the DAG-cascade scenario
-- Task Monitoring needs to detect via GRAPH_RUN_GROUP_ID correlation.
create or replace task DEV_TEST_DB.SALES."TASK__DAG_CHILD_FAIL"
    warehouse = DEV_TEST_WH
    comment   = 'DAG child task that ALWAYS fails (SELECT 1/0) -- exercises task-failure and DAG-cascade-skip detection.'
    after DEV_TEST_DB.SALES."TASK__DAG_ROOT"
as
    select 1/0;

-- Grandchild of the failing task -- should be SKIPPED when the parent fails.
create or replace task DEV_TEST_DB.SALES."TASK__DAG_GRANDCHILD_SKIPPED"
    warehouse = DEV_TEST_WH
    comment   = 'Should be reported as SKIPPED whenever TASK__DAG_CHILD_FAIL fails -- DAG cascade fixture.'
    after DEV_TEST_DB.SALES."TASK__DAG_CHILD_FAIL"
as
    insert into DEV_TEST_DB.SALES.TASK_DAG_LOG (step) values ('grandchild_should_be_skipped');

-- Resume children/grandchild first, then the root last (Snowflake requires
-- resuming a DAG bottom-up).
alter task DEV_TEST_DB.SALES."TASK__DAG_GRANDCHILD_SKIPPED" resume;
alter task DEV_TEST_DB.SALES."TASK__DAG_CHILD_FAIL"          resume;
alter task DEV_TEST_DB.SALES."TASK__DAG_CHILD_OK"            resume;
alter task DEV_TEST_DB.SALES."TASK__DAG_ROOT"                resume;

-- Fire the DAG on demand rather than waiting for the hourly schedule:
execute task DEV_TEST_DB.SALES."TASK__DAG_ROOT";

-- After a minute or two, inspect results with:
-- select * from table(information_schema.task_history(
--     task_name => 'TASK__DAG_ROOT', scheduled_time_range_start => dateadd('hour', -1, current_timestamp())));

/*-----------------------------------------------------------------------------
  4b. ALERTS -- one working alert, one that errors on its condition, per
      AUTH/MONITORING docs' alert-failure scenarios.
-----------------------------------------------------------------------------*/

-- Working alert: fires when new PAYOUTS rows appear (always true given the
-- seed data above), logs to RBAC__ALERT_LOG as a stand-in sink.
create or replace alert DEV_TEST_DB.SALES."DEV_TEST__ALERT__WORKING"
    warehouse = DEV_TEST_WH
    schedule  = 'USING CRON 0 0 1 * * UTC'
    comment   = 'Working alert fixture -- condition always true, used as a healthy comparison in Alert Monitoring. Runs monthly (1st, 00:00 UTC) to avoid unnecessary warehouse spend -- use EXECUTE ALERT to fire on demand.'
if (exists (select 1 from DEV_TEST_DB.SALES.PAYOUTS))
then
    insert into ACCOUNT_ADMIN.MONITORING."RBAC__ALERT_LOG"
        (EVENT_TIMESTAMP_UTC, EVENT_CATEGORY, MESSAGE)
    values (current_timestamp(), 'ALERT_FIRED', 'DEV_TEST__ALERT__WORKING fired successfully.');

-- Broken alert: its condition query references a table that does not
-- exist, so the alert's CONDITION_STATE should surface as an error in
-- ACCOUNT_USAGE.ALERT_HISTORY -- exercising Alert Monitoring's error path.
create or replace alert DEV_TEST_DB.SALES."DEV_TEST__ALERT__BROKEN"
    warehouse = DEV_TEST_WH
    schedule  = 'USING CRON 0 0 1 * * UTC'
    comment   = 'Broken alert fixture -- condition references a non-existent table to force a CONDITION_STATE error. Runs monthly (1st, 00:00 UTC) to avoid unnecessary warehouse spend -- use EXECUTE ALERT to fire on demand.'
if (exists (select 1 from DEV_TEST_DB.SALES.THIS_TABLE_DOES_NOT_EXIST))
then
    select 1;

alter alert DEV_TEST_DB.SALES."DEV_TEST__ALERT__WORKING" resume;
alter alert DEV_TEST_DB.SALES."DEV_TEST__ALERT__BROKEN"  resume;

-- Fire both on demand:
execute alert DEV_TEST_DB.SALES."DEV_TEST__ALERT__WORKING";
execute alert DEV_TEST_DB.SALES."DEV_TEST__ALERT__BROKEN";

/*-----------------------------------------------------------------------------
  4c. SNOWPIPE INGESTION -- one working pipe and one deliberately broken
      pipe (malformed file -> numeric conversion error), both on internal
      stages so no external cloud credentials are required, for Data
      Ingestion monitoring (PIPE_USAGE_HISTORY / COPY_HISTORY).
-----------------------------------------------------------------------------*/

create or replace file format DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT
    type = csv
    field_delimiter = ','
    skip_header = 1
    comment = 'CSV file format for ingestion fixtures.';

-- Working path: internal named stage + a landing table + a pipe.
create or replace stage DEV_TEST_DB.SALES.DEV_TEST_INTERNAL_STAGE
    file_format = DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT
    comment = 'Internal stage for the working Snowpipe fixture.';

create or replace table DEV_TEST_DB.SALES.DEV_TEST_INGEST_LANDING (
    id     number,
    name   varchar,
    amount number(18,2)
);

create or replace pipe DEV_TEST_DB.SALES."DEV_TEST__PIPE__WORKING"
    auto_ingest = false
    comment = 'Working Snowpipe fixture -- loads from an internal stage via manual REFRESH.'
as
    copy into DEV_TEST_DB.SALES.DEV_TEST_INGEST_LANDING
    from @DEV_TEST_DB.SALES.DEV_TEST_INTERNAL_STAGE
    file_format = (format_name = DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT);

-- Generate a couple of demo CSV files on the internal stage using
-- GET_PRESIGNED_URL/PUT is a client-side operation, so instead we stage
-- data purely in SQL by writing a table then unloading it to the stage,
-- which populates real files the pipe/COPY_HISTORY can then load.
copy into @DEV_TEST_DB.SALES.DEV_TEST_INTERNAL_STAGE/demo_batch_1/
from (
    select seq4(), 'demo_row_' || seq4(), uniform(1,1000,random())::number(18,2)
    from table(generator(rowcount => 100))
)
file_format = (format_name = DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT)
overwrite = true;

alter pipe DEV_TEST_DB.SALES."DEV_TEST__PIPE__WORKING" refresh;

-- Broken path: three approaches were tried and rejected before this one --
-- see git history for the full trail. In short: this account's Snowpipe
-- swallows row-level/parse-level errors unconditionally (a malformed
-- numeric value, a column-count mismatch, and an explicit-cast mismatch
-- all landed in COPY_HISTORY as STATUS='Loaded', ROW_COUNT=0,
-- ERROR_COUNT=0 -- indistinguishable from an empty/no-op load), and pipes
-- don't accept an ON_ERROR override to force a hard failure either. A
-- pointed-at-nonexistent-S3-bucket IAM/403 failure was also rejected: this
-- account validates bucket existence/reachability eagerly at CREATE STAGE
-- time, so that approach fails at CREATE time and needs real cloud
-- credentials to be portable anyway.
--
-- What *does* produce a real, durable failure signal: a pipe whose owning
-- role has no privilege on its target table. SYSTEM$PIPE_STATUS reports
-- executionState='STOPPED_MISSING_TABLE' for this -- confirmed live against
-- this account -- and Data Ingestion monitoring now reads that signal
-- directly (DataIngestionService._get_execution_failure), since a pipe
-- stuck this way never attempts a load and so never produces a
-- COPY_HISTORY row for the app to inspect either.
--
-- The locked table is deliberately created and owned by ACCOUNTADMIN, with
-- no grant issued to DEV_TEST_ADMIN, before switching back to DEV_TEST_ADMIN
-- to own the pipe -- ownership of the *table* would otherwise grant
-- DEV_TEST_ADMIN implicit rights regardless of any explicit REVOKE.
use role ACCOUNTADMIN;

create or replace table DEV_TEST_DB.SALES.DEV_TEST_INGEST_LANDING_LOCKED (
    id     number,
    name   varchar,
    amount number(18,2)
);

use role DEV_TEST_ADMIN;

copy into @DEV_TEST_DB.SALES.DEV_TEST_INTERNAL_STAGE/demo_batch_broken/
from (
    select 1, 'demo_row_bad', 1
)
file_format = (format_name = DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT)
overwrite = true;

create or replace pipe DEV_TEST_DB.SALES."DEV_TEST__PIPE__BROKEN"
    auto_ingest = false
    comment = 'Broken Snowpipe fixture -- targets a table DEV_TEST_ADMIN has no privilege on, so the pipe execution state is permanently STOPPED_MISSING_TABLE, simulating a pipe/access failure for Data Ingestion monitoring.'
as
    copy into DEV_TEST_DB.SALES.DEV_TEST_INGEST_LANDING_LOCKED
    from @DEV_TEST_DB.SALES.DEV_TEST_INTERNAL_STAGE/demo_batch_broken/
    file_format = (format_name = DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT);

-- This REFRESH is expected to fail permanently: DEV_TEST_ADMIN cannot
-- INSERT into DEV_TEST_INGEST_LANDING_LOCKED, so
-- SYSTEM$PIPE_STATUS('DEV_TEST_DB.SALES.DEV_TEST__PIPE__BROKEN') should
-- report executionState='STOPPED_MISSING_TABLE' shortly after this runs --
-- that is the point of this fixture.
alter pipe DEV_TEST_DB.SALES."DEV_TEST__PIPE__BROKEN" refresh;

-- Inspect the working pipe's ingestion outcomes with:
-- select * from table(information_schema.copy_history(
--     table_name => 'DEV_TEST_DB.SALES.DEV_TEST_INGEST_LANDING',
--     start_time => dateadd('hour', -1, current_timestamp())));
--
-- The broken pipe never reaches COPY_HISTORY at all (see comment above) --
-- inspect its permanent failure state with:
-- select system$pipe_status('DEV_TEST_DB.SALES.DEV_TEST__PIPE__BROKEN');

/*-----------------------------------------------------------------------------
  4d. ACCESS HISTORY / EXFILTRATION HEURISTIC DATA
-----------------------------------------------------------------------------*/

-- 4d.1 A "PII" base table plus a view over it, registered in
--      SENSITIVE_OBJECTS, so that querying the view generates an
--      ACCESS_HISTORY row with a sensitive base object.
create or replace table DEV_TEST_DB.SALES.DEV_TEST_PII_CUSTOMERS (
    customer_id number,
    full_name   varchar,
    email       varchar,
    ssn_last4   varchar
);

insert into DEV_TEST_DB.SALES.DEV_TEST_PII_CUSTOMERS
select seq4(), 'Customer ' || seq4(), 'customer' || seq4() || '@example.com', lpad(uniform(0,9999,random())::varchar,4,'0')
from table(generator(rowcount => 1000));

create or replace view DEV_TEST_DB.SALES.DEV_TEST_PII_CUSTOMERS_V as
    select customer_id, full_name, email from DEV_TEST_DB.SALES.DEV_TEST_PII_CUSTOMERS;

insert into INTERLOCK_DB.INTERLOCK_CONTROLS."SENSITIVE_OBJECTS"
    ("DATABASE_NAME","SCHEMA_NAME","OBJECT_NAME","COLUMN_NAME","OBJECT_TYPE","SENSITIVITY","REASON")
values
    ('DEV_TEST_DB','SALES','DEV_TEST_PII_CUSTOMERS', null, 'TABLE', 'PII', 'Fixture PII table for Access History monitoring.'),
    ('DEV_TEST_DB','SALES','DEV_TEST_PII_CUSTOMERS', 'SSN_LAST4', 'TABLE', 'RESTRICTED', 'Fixture restricted column.');

-- Run this query yourself (as any role with access) to generate a real
-- ACCESS_HISTORY row touching the sensitive view/base table:
select * from DEV_TEST_DB.SALES.DEV_TEST_PII_CUSTOMERS_V limit 10;

-- 4d.2 Large synthetic table + bulk export to trigger the exfiltration
--      heuristic (>100k rows via COPY INTO / UNLOAD).
create or replace table DEV_TEST_DB.SALES.DEV_TEST_BULK_EXPORT_SOURCE (
    id    number,
    payload varchar
);

insert into DEV_TEST_DB.SALES.DEV_TEST_BULK_EXPORT_SOURCE
select seq4(), randstr(50, random())
from table(generator(rowcount => 120000));  -- > 100k rows, per the exfiltration threshold

copy into @DEV_TEST_DB.SALES.DEV_TEST_INTERNAL_STAGE/bulk_export/
from DEV_TEST_DB.SALES.DEV_TEST_BULK_EXPORT_SOURCE
file_format = (format_name = DEV_TEST_DB.SALES.DEV_TEST_CSV_FORMAT)
overwrite = true
header = true;

-- This COPY INTO of 120,000 rows should appear in ACCESS_HISTORY with
-- ROWS_PRODUCED > 100,000, exercising the exfiltration-heuristic UI.

/*-----------------------------------------------------------------------------
  4e. LOGIN HISTORY -- brute force / failed-login scenarios
-----------------------------------------------------------------------------*/

-- MANUAL STEP / CANNOT BE SCRIPTED IN SQL:
-- LOGIN_HISTORY is populated only by real authentication attempts against
-- Snowflake's login endpoint; it cannot be seeded via INSERT (it's a
-- read-only ACCOUNT_USAGE view) or triggered from within a SQL session.
--
-- To trigger the brute-force detector (LOGIN_HISTORY.md: >10 failed logins
-- within a 15-minute window from LOGIN_HISTORY), run from a terminal
-- OUTSIDE this SQL session, e.g. using SnowSQL:
--
--   for i in $(seq 1 11); do
--     snowsql -a <account_locator> -u DEV_TEST_SVC_LEGACY_PASSWORD \
--       -o exit_on_error=false <<< "!exit" ;
--   done
--
-- (SnowSQL will prompt for a password each time -- enter an intentionally
-- wrong one, or set SNOWSQL_PWD to a bad value, e.g.
-- `SNOWSQL_PWD=wrong-password snowsql -a <account> -u DEV_TEST_SVC_LEGACY_PASSWORD -o exit_on_error=false`)
-- so all 11 attempts fail within under 15 minutes and populate
-- LOGIN_HISTORY with IS_SUCCESS = FALSE / ERROR_CODE = 3901
-- (INCORRECT_PASSWORD) rows from the same CLIENT_IP.
--
-- To test other documented error codes (USER_DISABLED, NETWORK_POLICY_BLOCKED,
-- MFA_CANCELLED), you can more directly trigger NETWORK_POLICY_BLOCKED from
-- SQL by attaching a restrictive policy to yourself and then attempting to
-- reconnect from an excluded IP -- e.g.:
--   alter user DEV_TEST_COMPLIANT_ADMIN set network_policy = DEV_TEST_NARROW_POLICY;
--   -- then attempt to log in as DEV_TEST_COMPLIANT_ADMIN from any IP other
--   -- than 203.0.113.10 -- Snowflake will reject with NETWORK_POLICY_BLOCKED.

/*-----------------------------------------------------------------------------
  4f. NOTIFICATIONS -- channel registration is app-side, not SQL
-----------------------------------------------------------------------------*/

-- Notification channels (email/Slack/webhook) are configured through
-- InterLock's own Notifications tab/API, not via Snowflake DDL. To test
-- webhook delivery end-to-end without standing up your own receiver, point
-- a channel at a disposable inspector such as https://webhook.site (grab
-- your unique URL from that site) and use a payload similar to:
--
-- {
--   "event_category": "RBAC_DRIFT",
--   "severity": "CRITICAL",
--   "message": "Out-of-Band Grant detected: GRANT ALL PRIVILEGES ON TABLE PAYOUTS to DEV_TEST__ROGUE_ADMIN",
--   "database": "DEV_TEST_DB",
--   "schema": "SALES",
--   "role": "DEV_TEST__ROGUE_ADMIN",
--   "detected_at": "2026-01-01T06:00:00Z"
-- }
--
-- Snowflake itself can also natively call a webhook from a task/alert
-- action via SYSTEM$SEND_EMAIL or a notification integration if you want
-- Snowflake-side delivery testing rather than pure app-side testing:
-- create notification integration if not exists DEV_TEST_EMAIL_INT
--     type = email
--     enabled = true
--     comment = 'Fixture email notification integration for Notifications tab testing.';


/*=============================================================================
  SECTION 5 -- TRUST CENTER NOTES

  SNOWFLAKE.TRUST_CENTER findings (queried via SNOWFLAKE.TRUST_CENTER.FINDINGS
  in snowflake_monitoring_execution_gateway.py) are produced by Snowflake's
  own managed CIS-benchmark / threat-intelligence scanners. They are
  READ-ONLY: you cannot INSERT synthetic findings, and scans run on
  Snowflake's own schedule (documented weekly, Sundays, in CONFIG.md) -- so
  a finding created here will not appear immediately.

  Prerequisite grant (see also SECTION 0.4b):
    GRANT DATABASE ROLE SNOWFLAKE.TRUST_CENTER_VIEWER TO ROLE DEV_TEST_ADMIN;

  If that grant is unavailable in your account (edition/feature not
  enabled), InterLock is expected to show clear setup instructions instead
  of crashing -- worth testing that fallback path deliberately by NOT
  granting it and opening the Trust Center tab.

  To realistically generate a finding a CIS-style scanner is likely to flag,
  create an intentionally over-permissive grant to PUBLIC (Trust Center's
  CIS 2.x rules commonly check for objects/roles granted broadly to PUBLIC):
=============================================================================*/

grant select on table DEV_TEST_DB.SALES.DEV_TEST_PII_CUSTOMERS to role PUBLIC;
-- Also relevant to Trust Center's documented CIS 2.1 example (password
-- policy minimum length < 14 -- HIGH): create a weak password policy.
-- NOTE: PASSWORD_MIN_LENGTH has a hard floor of 8 in Snowflake -- 6 is
-- rejected outright. 8 is still well below the CIS 2.1 recommended 14, so
-- it still triggers the same finding.
create password policy if not exists ACCOUNT_ADMIN.ACCESS_CONTROL.DEV_TEST_WEAK_PASSWORD_POLICY
    password_min_length = 8
    comment = 'Deliberately weak (<14 char minimum) to trigger a CIS 2.1-style Trust Center finding.';
-- Attach it somewhere real for the scanner to notice, e.g.:
-- alter user DEV_TEST_SVC_LEGACY_PASSWORD set password policy ACCOUNT_ADMIN.ACCESS_CONTROL.DEV_TEST_WEAK_PASSWORD_POLICY;

-- Note: Trust Center scans run on Snowflake's own cadence -- there is no
-- SQL command to force an immediate rescan. Allow up to the documented
-- weekly cycle, or check Snowsight's own Trust Center UI for "last scanned"
-- timestamps to know when new findings are expected.


/*=============================================================================
  SECTION 6 -- VERIFICATION QUERIES (read-only, safe to run anytime)
=============================================================================*/

-- RBAC: confirm both aligned and rogue account roles exist.
show roles like 'DEV_TEST%';
show database roles in database DEV_TEST_DB;

-- Auth_Network: confirm policies and users are wired up.
show authentication policies like 'DEV_TEST%';
show network policies like 'DEV_TEST%';
show network policies like 'INTERLOCK_ACCOUNT_POLICY';
show users like 'DEV_TEST%';

-- Monitoring: recent task/alert/pipe activity for this fixture set.
select * from table(information_schema.task_history(
    task_name => 'TASK__DAG_ROOT',
    scheduled_time_range_start => dateadd('hour', -1, current_timestamp())))
order by scheduled_time desc;

select * from table(information_schema.alert_history(
    alert_name => 'DEV_TEST__ALERT__BROKEN',
    scheduled_time_range_start => dateadd('hour', -1, current_timestamp())))
order by scheduled_time desc;

select * from table(information_schema.copy_history(
    table_name => 'DEV_TEST_DB.SALES.DEV_TEST_INGEST_LANDING',
    start_time => dateadd('hour', -1, current_timestamp())));

-- The broken pipe never reaches COPY_HISTORY -- check its execution state instead.
select system$pipe_status('DEV_TEST_DB.SALES.DEV_TEST__PIPE__BROKEN');

select * from INTERLOCK_DB.INTERLOCK_CONTROLS."SENSITIVE_OBJECTS";
select * from INTERLOCK_DB.INTERLOCK_CONTROLS."MANAGED_DATABASES";


/*=============================================================================
  SECTION 7 -- CLEANUP  (commented out by default -- opt in)

  Uncomment and run top-to-bottom to remove everything this script created.
  Tasks/alerts/pipes must be suspended before being dropped where noted.
=============================================================================*/

-- use role DEV_TEST_ADMIN;
--
-- alter task if exists DEV_TEST_DB.SALES."TASK__DAG_ROOT" suspend;
-- alter task if exists DEV_TEST_DB.SALES."TASK__DAG_CHILD_OK" suspend;
-- alter task if exists DEV_TEST_DB.SALES."TASK__DAG_CHILD_FAIL" suspend;
-- alter task if exists DEV_TEST_DB.SALES."TASK__DAG_GRANDCHILD_SKIPPED" suspend;
-- alter task if exists ACCOUNT_ADMIN.MONITORING."TASK__SNAPSHOT_ACCESS_HISTORY" suspend;
-- alter alert if exists DEV_TEST_DB.SALES."DEV_TEST__ALERT__WORKING" suspend;
-- alter alert if exists DEV_TEST_DB.SALES."DEV_TEST__ALERT__BROKEN" suspend;
--
-- drop pipe if exists DEV_TEST_DB.SALES."DEV_TEST__PIPE__WORKING";
-- drop pipe if exists DEV_TEST_DB.SALES."DEV_TEST__PIPE__BROKEN";
--
-- drop database if exists DEV_TEST_DB;
-- drop database if exists DEV_TEST_DATA_LAKE;
--
-- drop schema if exists ACCOUNT_ADMIN.MONITORING;
-- drop schema if exists ACCOUNT_ADMIN.ACCESS_CONTROL;
-- -- (leave ACCOUNT_ADMIN database itself intact if other, non-fixture
-- --  objects rely on it; only drop the database if this script created it)
-- -- drop database if exists ACCOUNT_ADMIN;
--
-- drop user if exists DEV_TEST_USER_JDOE;
-- drop user if exists DEV_TEST_SVC_COMPLIANT;
-- drop user if exists DEV_TEST_SVC_LEGACY_PASSWORD;
-- drop user if exists DEV_TEST_BREAK_GLASS_ADMIN;
-- drop user if exists DEV_TEST_COMPLIANT_ADMIN;
--
-- drop role if exists "DEV_TEST__ENGINEER";
-- drop role if exists "DEV_TEST__ROGUE_ADMIN";
-- drop role if exists "DEV_TEST__ANALYST";
-- drop role if exists "DEV_TEST__STAGING";
-- drop role if exists "SalesTeamAccessRole_FINAL_v2";
-- drop role if exists DEV_TEST_ADMIN;
--
-- drop authentication policy if exists DEV_TEST_HUMAN_STANDARD_POL;
-- drop authentication policy if exists DEV_TEST_HUMAN_ADMIN_POL;
-- drop authentication policy if exists DEV_TEST_SERVICE_PRINCIPAL_POL;
-- drop authentication policy if exists DEV_TEST_SERVICE_PRINCIPAL_LEGACY_POL;
--
-- drop network policy if exists DEV_TEST_NARROW_POLICY;
-- drop network policy if exists DEV_TEST_BROAD_POLICY;
-- drop network policy if exists DEV_TEST_UNRESTRICTED_POLICY;
-- drop network policy if exists INTERLOCK_ACCOUNT_POLICY;
-- drop network policy if exists CORP_DEFAULT_POLICY;
-- drop network policy if exists SERVICE_ACCT_POLICY;
-- drop network policy if exists VENDOR_POLICY;
--
-- drop password policy if exists ACCOUNT_ADMIN.ACCESS_CONTROL.DEV_TEST_WEAK_PASSWORD_POLICY;
--
-- drop warehouse if exists DEV_TEST_WH;
-- drop warehouse if exists GOV_MONITORING_WH;

/*=============================================================================
  END OF DEVELOPMENT_OBJECTS_SF.sql
=============================================================================*/
