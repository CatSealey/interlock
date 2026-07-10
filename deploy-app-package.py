#!/usr/bin/env python3
"""
InterLock Native App Deployment Engine
An OOP/SOLID-compliant automated deployment utility.
"""

import os
import re
import sys
import argparse
import subprocess
from typing import List, Optional
import snowflake.connector
from snowflake.connector.cursor import SnowflakeCursor


class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'


class Logger:
    @staticmethod
    def header(text: str) -> None:
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

    @staticmethod
    def success(text: str) -> None:
        print(f"{Colors.GREEN}✅ {text}{Colors.END}")

    @staticmethod
    def error(text: str) -> None:
        print(f"{Colors.RED}❌ {text}{Colors.END}")

    @staticmethod
    def info(text: str) -> None:
        print(f"{Colors.BLUE}ℹ️  {text}{Colors.END}")


class SnowflakeConnectionContext:
    """Manages a single authenticated runtime session."""
    def __init__(self, connection_name: str):
        self.connection_name = connection_name
        self.conn: Optional[snowflake.connector.SnowflakeConnection] = None

    def connect(self) -> snowflake.connector.SnowflakeConnection:
        if not self.conn:
            Logger.info(f"Establishing single authentication context via: {self.connection_name}")
            # Automatically extracts credentials from your ~/.snowflake/config.toml configuration file
            self.conn = snowflake.connector.connect(connection_name=self.connection_name)
            Logger.success("Session authenticated successfully.")
        return self.conn

    def close(self) -> None:
        if self.conn:
            self.conn.close()


class VersionOrchestrator:
    """Calculates and manages application package version state loops."""
    def __init__(self, conn: snowflake.connector.SnowflakeConnection):
        self.conn = conn

    def determine_next_version(self, package_name: str) -> str:
        Logger.info("Analyzing existing application package versions...")
        cursor = self.conn.cursor()
        numeric_versions: List[int] = []
        
        try:
            cursor.execute(f"SHOW VERSIONS IN APPLICATION PACKAGE {package_name};")
            for row in cursor:
                # Snowflake maps output columns safely. Let's extract the version tag row element
                version_str = row[0] 
                match = re.search(r'[vV](\d+)', version_str)
                if match:
                    numeric_versions.append(int(match.group(1)))
        except snowflake.connector.errors.ProgrammingError:
            # Package doesn't exist yet
            return "v1"

        if not numeric_versions:
            return "v1"

        if len(numeric_versions) >= 2:
            oldest_version = f"v{min(numeric_versions)}"
            self.deregister_version(package_name, oldest_version)

        return f"v{max(numeric_versions) + 1}"

    def deregister_version(self, package_name: str, version: str) -> None:
        Logger.info(f"Max version capacity reached. Deregistering oldest version: {version}")
        cursor = self.conn.cursor()
        try:
            cursor.execute(f"ALTER APPLICATION PACKAGE {package_name} DEREGISTER VERSION {version};")
            Logger.success(f"Deregistered {version}")
        except Exception as e:
            Logger.error(f"Failed to deregister {version}: {e}")


class DeploymentGateway:
    """Handles infrastructure compilation and file stage streaming operations."""
    def __init__(self, conn: snowflake.connector.SnowflakeConnection):
        self.conn = conn

    def execute_script_block(self, sql_block: str) -> None:
        cursor = self.conn.cursor()
        # Splits multi-statement blocks cleanly to execute them sequentially on the single session link
        statements = [stmt.strip() for stmt in sql_block.split(";") if stmt.strip()]
        for statement in statements:
            cursor.execute(statement)

    def upload_files(self, stage_path: str, files: List[str]) -> None:
        Logger.info("Streaming app files to stage layer...")
        cursor = self.conn.cursor()
        for filename in files:
            if not os.path.exists(filename):
                raise FileNotFoundError(f"Missing mandatory source asset: {filename}")
            
            # Reuses the single active network tunnel connection context to upload assets
            local_path = os.path.abspath(filename)
            cursor.execute(f"PUT file://{local_path} @{stage_path} AUTO_COMPRESS=FALSE OVERWRITE=TRUE;")
            Logger.success(f"Staged asset: {filename}")


class NativeAppDeployer:
    """Orchestrates the unified deployment workflow sequence."""
    def __init__(self, context: SnowflakeConnectionContext):
        self.context = context
        self.package_name = "INTERLOCK_PKG"
        self.app_name = "INTERLOCK"
        self.stage_path = f"{self.package_name}.INTERLOCK_APP_SRC.INTERLOCK_APP_STAGE"

    def run(self, upload_files: List[str]) -> bool:
        Logger.header("Deploying Native App Engine")
        
        try:
            conn = self.context.connect()
            version_service = VersionOrchestrator(conn)
            gateway = DeploymentGateway(conn)

            # Step 1: Version Calculation
            next_version = version_service.determine_next_version(self.package_name)
            Logger.info(f"Target execution version: {next_version}")

            # Step 2: Infrastructure Provisioning
            Logger.info("Provisioning workspace containers...")
            setup_sql = f"""
            USE ROLE ACCOUNTADMIN;
            CREATE APPLICATION PACKAGE IF NOT EXISTS {self.package_name};
            CREATE SCHEMA IF NOT EXISTS {self.package_name}.interlock_app_src;
            CREATE STAGE IF NOT EXISTS {self.stage_path};
            """
            gateway.execute_script_block(setup_sql)

            # Step 3: Stream Files
            gateway.upload_files(self.stage_path, upload_files)

            # Step 4: Finalize App Assembly
            Logger.info(f"Registering deployment model as: {next_version}")
            final_sql = f"""
            USE ROLE ACCOUNTADMIN;
            ALTER APPLICATION PACKAGE {self.package_name} REGISTER VERSION {next_version} USING @{self.stage_path};
            DROP APPLICATION IF EXISTS {self.app_name};
            CREATE APPLICATION {self.app_name} FROM APPLICATION PACKAGE {self.package_name} USING VERSION {next_version} PATCH 0;
            """
            gateway.execute_script_block(final_sql)
            
            Logger.header("✅ Deployment Complete!")
            return True

        except Exception as e:
            Logger.error(f"Deployment pipeline halted: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(description="SOLID InterLock Native App Deployer")
    parser.add_argument("--connection", default="personal-testing", help="Snowflake profile target name")
    args = parser.parse_args()

    upload_assets = ["interlock.py", "manifest.yml", "setup_script.sql", "README.md"]
    
    context = SnowflakeConnectionContext(connection_name=args.connection)
    deployer = NativeAppDeployer(context)
    
    success = False
    try:
        success = deployer.run(upload_assets)
    finally:
        context.close()
        
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()