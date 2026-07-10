#!/usr/bin/env python3
"""
InterLock Native App Deployment Script

Deploys the Native App package to your Snowflake account.

Usage:
    python3 deploy-app-package.py [--version 1.0.0] [--connection personal-testing]
"""

import subprocess
import sys
import yaml
from typing import Optional
import argparse


class Colors:
    """ANSI color codes."""
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    END = '\033[0m'


def print_header(text: str) -> None:
    """Print formatted header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")


def print_success(text: str) -> None:
    """Print success message."""
    print(f"{Colors.GREEN}✅ {text}{Colors.END}")


def print_error(text: str) -> None:
    """Print error message."""
    print(f"{Colors.RED}❌ {text}{Colors.END}")


def print_info(text: str) -> None:
    """Print info message."""
    print(f"{Colors.BLUE}ℹ️  {text}{Colors.END}")


def print_warning(text: str) -> None:
    """Print warning message."""
    print(f"{Colors.YELLOW}⚠️  {text}{Colors.END}")


def check_prerequisites() -> bool:
    """Check that all prerequisites are met."""
    print_header("Checking Prerequisites")

    checks = [
        ("Snowflake CLI", ["snow", "--version"]),
        ("manifest.yml exists", ["test", "-f", "manifest.yml"]),
        ("setup_script.sql exists", ["test", "-f", "setup_script.sql"]),
        ("interlock.py exists", ["test", "-f", "interlock.py"]),
    ]

    all_pass = True
    for check_name, cmd in checks:
        try:
            result = subprocess.run(cmd, capture_output=True, timeout=5)
            if result.returncode == 0:
                print_success(check_name)
            else:
                print_error(check_name)
                all_pass = False
        except Exception as e:
            print_error(f"{check_name}: {str(e)}")
            all_pass = False

    return all_pass


def get_version_from_manifest() -> Optional[str]:
    """Extract version from manifest.yml."""
    try:
        with open("manifest.yml", "r") as f:
            manifest = yaml.safe_load(f)
            version = manifest.get("version", {}).get("name")
            if version:
                print_success(f"Found version in manifest: {version}")
                return version
    except Exception as e:
        print_error(f"Could not read manifest.yml: {e}")
    return None


def run_command(cmd: list, description: str) -> bool:
    """Run a command and return success status."""
    print_info(f"Running: {' '.join(cmd)}")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

        if result.returncode == 0:
            print_success(description)
            if result.stdout:
                print(f"  {result.stdout.strip()}")
            return True
        else:
            print_error(f"{description} failed")
            if result.stderr:
                print(f"  Error: {result.stderr.strip()}")
            return False
    except subprocess.TimeoutExpired:
        print_error(f"{description} timed out (>5 minutes)")
        return False
    except Exception as e:
        print_error(f"{description}: {str(e)}")
        return False


def deploy_app(connection: str) -> bool:
    """Deploy the app package using SQL."""
    print_header("Deploying Native App")

    # Step 0: Get next version number for development
    print_info("Step 0: Determining next version number")

    # Check existing versions
    check_versions = "SHOW VERSIONS IN APPLICATION PACKAGE interlock_pkg;"
    cmd_check = ["snow", "sql", "-c", connection, "-q", check_versions]
    result = subprocess.run(cmd_check, capture_output=True, text=True, timeout=30)

    # Parse existing versions to find latest
    import re
    versions = []
    if result.returncode == 0:
        # Extract version patterns like v1.0.0
        version_matches = re.findall(r'[vV](\d+)', result.stdout)
        versions = sorted(version_matches, key=lambda x: [int(n) for n in x.split('.')])

    # Determine next version (use simple numeric versions: v1, v2, v3, etc.)
    if versions:
        # Extract just the numeric part and increment
        numeric_versions = []
        for v in versions:
            # Handle both v1.0.0 and v1 formats
            match = re.match(r'(\d+)', v)
            if match:
                numeric_versions.append(int(match.group(1)))

        next_num = max(numeric_versions) + 1 if numeric_versions else 1
        next_version = f"v{next_num}"

        # If we're at max versions (2), deregister the oldest
        if len(versions) >= 2:
            oldest_num = min(numeric_versions)
            oldest_version = f"v{oldest_num}"
            print_info(f"Max versions reached. Deregistering oldest: {oldest_version}")
            deregister_sql = f"ALTER APPLICATION PACKAGE interlock_pkg DEREGISTER VERSION {oldest_version};"
            with open("/tmp/interlock_deregister.sql", "w") as f:
                f.write(deregister_sql)
            cmd_dereg = ["snow", "sql", "-c", connection, "-f", "/tmp/interlock_deregister.sql"]
            run_command(cmd_dereg, f"Deregister {oldest_version}")
    else:
        # First deployment
        next_version = "v1"
        print_info("First deployment - using v1")

    print_info(f"Next version will be: {next_version}")

    # Step 1: Create package infrastructure (1 login)
    setup_sql = """
CREATE APPLICATION PACKAGE IF NOT EXISTS interlock_pkg;
CREATE SCHEMA IF NOT EXISTS interlock_pkg.interlock_app_src;
CREATE STAGE IF NOT EXISTS interlock_pkg.interlock_app_src.interlock_app_stage;
"""
    with open("/tmp/interlock_setup.sql", "w") as f:
        f.write(setup_sql)

    print_info("Step 1: Creating package infrastructure")
    cmd = ["snow", "sql", "-c", connection, "-f", "/tmp/interlock_setup.sql"]
    if not run_command(cmd, "Package infrastructure ready"):
        return False

    # Step 2: Upload all files (combined into single session with multiple PUTs)
    print_info("Step 2: Uploading app files (may prompt for login once)")
    upload_files = ["interlock.py", "manifest.yml", "setup_script.sql", "README.md"]

    # Combine all PUT commands into a single file
    put_commands = "\n".join([
        f"PUT file://./{filename} @interlock_pkg.interlock_app_src.interlock_app_stage/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;"
        for filename in upload_files
    ])

    with open("/tmp/interlock_uploads.sql", "w") as f:
        f.write(put_commands)

    cmd = ["snow", "sql", "-c", connection, "-f", "/tmp/interlock_uploads.sql"]
    if not run_command(cmd, "Upload all app files"):
        return False

    # Step 3: Register version and create application
    print_info("Step 3: Registering version and creating application")
    print_info(f"Deploying version: {next_version}")

    # Register version and create application
    final_sql = f"""
ALTER APPLICATION PACKAGE interlock_pkg REGISTER VERSION {next_version}
  USING @interlock_pkg.interlock_app_src.interlock_app_stage;
DROP APPLICATION IF EXISTS interlock;
CREATE APPLICATION interlock
  FROM APPLICATION PACKAGE interlock_pkg
  USING VERSION {next_version};
"""

    with open("/tmp/interlock_final.sql", "w") as f:
        f.write(final_sql)

    cmd = ["snow", "sql", "-c", connection, "-f", "/tmp/interlock_final.sql"]
    if not run_command(cmd, "Application deployed"):
        return False

    return True


def verify_deployment(connection: str) -> bool:
    """Verify the deployment."""
    print_header("Verifying Deployment")

    # Verify application package exists
    check_pkg = "SHOW APPLICATION PACKAGES LIKE 'interlock%';"
    cmd_pkg = ["snow", "sql", "-c", connection, "-q", check_pkg]
    pkg_ok = run_command(cmd_pkg, "Application package exists")

    # Verify application instance exists
    check_app = "SHOW APPLICATIONS LIKE 'interlock';"
    cmd_app = ["snow", "sql", "-c", connection, "-q", check_app]
    app_ok = run_command(cmd_app, "Application instance created")

    if pkg_ok and app_ok:
        print_info("Go to https://app.snowflake.com → Apps to launch InterLock")
        return True
    return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Deploy InterLock Native App to Snowflake")
    parser.add_argument(
        "--version",
        help="App version (default: read from manifest.yml)",
        default=None
    )
    parser.add_argument(
        "--connection",
        help="Snowflake connection name (default: personal-testing)",
        default="personal-testing"
    )
    parser.add_argument(
        "--skip-verify",
        action="store_true",
        help="Skip verification step"
    )

    args = parser.parse_args()

    print(f"\n{Colors.BOLD}{Colors.GREEN}InterLock Native App Deployment{Colors.END}\n")

    # Check prerequisites
    if not check_prerequisites():
        print_error("Prerequisites check failed")
        print_info("Install Snowflake CLI: https://docs.snowflake.com/en/developer-guide/snowflake-cli/installation")
        sys.exit(1)

    # Get version
    version = args.version or get_version_from_manifest()
    if not version:
        print_error("Could not determine version")
        sys.exit(1)

    print_info(f"Using connection: {args.connection}")
    print_info(f"Deploying version: {version}")

    # Deploy
    if not deploy_app(args.connection):
        print_error("Deployment failed")
        sys.exit(1)

    # Verify
    if not args.skip_verify:
        if not verify_deployment(args.connection):
            print_warning("Verification had issues, but deployment may still have succeeded")

    print_header("✅ Deployment Complete!")
    print(f"\n{Colors.GREEN}Next steps:{Colors.END}")
    print("  1. Go to https://app.snowflake.com")
    print("  2. Click 'Apps' in the left sidebar")
    print("  3. Find 'InterLock' and click to launch")
    print("  4. Grant permissions when prompted")
    print("  5. Test the app!\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Deployment cancelled by user{Colors.END}\n")
        sys.exit(0)
