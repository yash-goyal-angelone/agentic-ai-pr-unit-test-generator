"""
Go Module Setup Node.

Ensures the Go project is properly configured before running tests.
Handles vendoring, module syncing, and dependency management.
"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional

import structlog

from ..agents.state import AgentState
from ..config import get_settings

logger = structlog.get_logger()


def find_go_binary() -> Optional[str]:
    """
    Find the go binary in the system.
    
    Returns:
        Path to go binary, or None if not found
    """
    # First try using shutil.which (respects PATH)
    go_path = shutil.which("go")
    if go_path:
        return go_path
    
    # Try common installation locations
    common_paths = [
        "/usr/local/go/bin/go",
        "/opt/homebrew/bin/go",
        "/usr/bin/go",
        os.path.expanduser("~/go/bin/go"),
        "/usr/local/bin/go",
    ]
    
    for path in common_paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    
    return None


def run_go_command(go_binary: str, args: list[str], work_dir: Path, timeout: int = 120) -> tuple[bool, str]:
    """
    Run a go command and return success status and output.
    
    Args:
        go_binary: Path to go binary
        args: Command arguments (e.g., ["mod", "vendor"])
        work_dir: Working directory
        timeout: Timeout in seconds
        
    Returns:
        Tuple of (success, output)
    """
    cmd = [go_binary] + args
    
    try:
        # Setup environment with GitHub token for private repos
        env = os.environ.copy()
        
        # Configure Go to use GOPRIVATE for Angel One packages
        env["GOPRIVATE"] = "github.com/angel-one/*"
        
        # If GITHUB_TOKEN is available, configure git to use it
        settings = get_settings()
        if hasattr(settings, 'github_token') and settings.github_token:
            # Configure git credential helper to use the GitHub token
            git_config_cmd = [
                "git", "config", "--global", 
                "url.https://" + settings.github_token + "@github.com/.insteadOf",
                "https://github.com/"
            ]
            try:
                subprocess.run(git_config_cmd, capture_output=True, timeout=10)
                logger.info("configured_github_auth_for_go")
            except Exception:
                pass  # Not critical if this fails
        
        result = subprocess.run(
            cmd,
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        
        output = result.stdout + "\n" + result.stderr
        success = result.returncode == 0
        
        return success, output.strip()
        
    except subprocess.TimeoutExpired:
        return False, f"Command timed out after {timeout} seconds"
    except Exception as e:
        return False, f"Command failed: {str(e)}"


def check_uses_vendoring(work_dir: Path) -> bool:
    """
    Check if the project uses vendoring.
    
    Args:
        work_dir: Project directory
        
    Returns:
        True if project uses vendoring
    """
    # Check for vendor directory
    vendor_dir = work_dir / "vendor"
    if vendor_dir.exists() and vendor_dir.is_dir():
        return True
    
    # Check go.mod for vendor directives
    go_mod = work_dir / "go.mod"
    if go_mod.exists():
        try:
            content = go_mod.read_text()
            # Look for vendor-related comments or if there's a vendor directory mentioned
            if "vendor" in content.lower():
                return True
        except Exception:
            pass
    
    return False


def run(state: AgentState) -> AgentState:
    """
    Setup Go modules and dependencies before running tests.
    
    This node:
    1. Checks if Go is installed
    2. Detects if project uses vendoring
    3. Runs go mod tidy to ensure dependencies are correct
    4. Runs go mod vendor if vendoring is used
    5. Downloads missing dependencies
    
    Args:
        state: Current agent state
        
    Returns:
        Updated agent state
    """
    state.current_node = "go_module_setup"
    
    print("\n" + "=" * 80)
    print("📦 GO MODULE SETUP".center(80))
    print("=" * 80 + "\n")
    
    settings = get_settings()
    work_dir = Path(settings.repo_path)
    
    # Find go binary
    go_binary = find_go_binary()
    if not go_binary:
        logger.error("go_binary_not_found")
        print("❌ Go binary not found! Please install Go.")
        print("   This should have been caught earlier.\n")
        # Don't fail - let test_executor handle this
        return state
    
    logger.info("go_module_setup_started", work_dir=str(work_dir), go_binary=go_binary)
    print(f"📍 Repository: {work_dir}")
    print(f"🔧 Go binary: {go_binary}\n")
    
    # Check if go.mod exists
    go_mod = work_dir / "go.mod"
    if not go_mod.exists():
        logger.info("no_go_mod_found", work_dir=str(work_dir))
        print("ℹ️  No go.mod found - skipping module setup")
        print("   (Project might not use Go modules)\n")
        return state
    
    uses_vendoring = check_uses_vendoring(work_dir)
    logger.info("vendoring_check", uses_vendoring=uses_vendoring)
    
    if uses_vendoring:
        print("📦 Detected vendored dependencies")
    else:
        print("📦 Using standard Go modules")
    
    print("\n" + "-" * 80)
    
    # Step 1: Run go mod tidy
    print("1️⃣  Running 'go mod tidy' to sync dependencies...")
    logger.info("running_go_mod_tidy")
    
    success, output = run_go_command(go_binary, ["mod", "tidy"], work_dir)
    
    if success:
        print("   ✅ go mod tidy completed")
        logger.info("go_mod_tidy_success")
    else:
        print(f"   ⚠️  go mod tidy had issues:")
        print(f"      {output[:200]}")
        logger.warning("go_mod_tidy_failed", output=output[:500])
        # Continue anyway - might not be critical
    
    # Step 2: Run go mod vendor if vendoring is used
    if uses_vendoring:
        print("\n2️⃣  Running 'go mod vendor' to sync vendor directory...")
        logger.info("running_go_mod_vendor")
        
        success, output = run_go_command(go_binary, ["mod", "vendor"], work_dir, timeout=300)
        
        if success:
            print("   ✅ go mod vendor completed")
            logger.info("go_mod_vendor_success")
            
            # Count vendored packages
            vendor_dir = work_dir / "vendor"
            if vendor_dir.exists():
                try:
                    pkg_count = len(list(vendor_dir.glob("*/*")))
                    print(f"   📦 Vendored {pkg_count} packages")
                except Exception:
                    pass
        else:
            print(f"   ⚠️  go mod vendor had issues:")
            print(f"      {output[:200]}")
            logger.warning("go_mod_vendor_failed", output=output[:500])
    else:
        print("\n2️⃣  Skipping 'go mod vendor' (not using vendoring)")
    
    # Step 3: Run go mod download to ensure all deps are available
    print("\n3️⃣  Running 'go mod download' to fetch dependencies...")
    logger.info("running_go_mod_download")
    
    success, output = run_go_command(go_binary, ["mod", "download"], work_dir, timeout=300)
    
    if success:
        print("   ✅ go mod download completed")
        logger.info("go_mod_download_success")
    else:
        print(f"   ⚠️  go mod download had issues:")
        print(f"      {output[:200]}")
        logger.warning("go_mod_download_failed", output=output[:500])
    
    print("\n" + "-" * 80)
    print("✅ GO MODULE SETUP COMPLETE")
    print("=" * 80 + "\n")
    
    logger.info("go_module_setup_completed", uses_vendoring=uses_vendoring)
    
    return state

