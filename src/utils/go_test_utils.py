"""
Utilities for Go test operations.
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, Tuple

import structlog

logger = structlog.get_logger()


def check_go_installed() -> bool:
    """Check if Go is installed and accessible."""
    try:
        result = subprocess.run(
            ["go", "version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


def get_go_version() -> Optional[str]:
    """Get installed Go version."""
    try:
        result = subprocess.run(
            ["go", "version"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            # Output: "go version go1.21.0 darwin/arm64"
            parts = result.stdout.strip().split()
            if len(parts) >= 3:
                return parts[2]  # "go1.21.0"
        return None
    except (subprocess.SubprocessError, FileNotFoundError):
        return None


def run_go_fmt(file_path: Path) -> Tuple[bool, str]:
    """
    Run gofmt on a file.
    
    Args:
        file_path: Path to Go file
        
    Returns:
        Tuple of (success, formatted_content or error)
    """
    try:
        result = subprocess.run(
            ["gofmt", str(file_path)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return True, result.stdout
        return False, result.stderr
    except (subprocess.SubprocessError, FileNotFoundError) as e:
        return False, str(e)


def run_go_imports(file_path: Path) -> Tuple[bool, str]:
    """
    Run goimports on a file to fix imports.
    
    Args:
        file_path: Path to Go file
        
    Returns:
        Tuple of (success, formatted_content or error)
    """
    try:
        result = subprocess.run(
            ["goimports", str(file_path)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return True, result.stdout
        return False, result.stderr
    except FileNotFoundError:
        # goimports not installed, try gofmt
        logger.warning("goimports_not_found", falling_back_to="gofmt")
        return run_go_fmt(file_path)
    except subprocess.SubprocessError as e:
        return False, str(e)


def run_go_build(package_path: str, work_dir: Path) -> Tuple[bool, str]:
    """
    Run go build to check for compile errors.
    
    Args:
        package_path: Go package path
        work_dir: Working directory
        
    Returns:
        Tuple of (success, output)
    """
    try:
        result = subprocess.run(
            ["go", "build", package_path],
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=60,
            env={**os.environ, "CGO_ENABLED": "0"},
        )
        output = result.stdout + result.stderr
        return result.returncode == 0, output.strip()
    except subprocess.SubprocessError as e:
        return False, str(e)


def run_go_vet(package_path: str, work_dir: Path) -> Tuple[bool, str]:
    """
    Run go vet to check for issues.
    
    Args:
        package_path: Go package path
        work_dir: Working directory
        
    Returns:
        Tuple of (success, output)
    """
    try:
        result = subprocess.run(
            ["go", "vet", package_path],
            cwd=str(work_dir),
            capture_output=True,
            text=True,
            timeout=60,
        )
        output = result.stdout + result.stderr
        return result.returncode == 0, output.strip()
    except subprocess.SubprocessError as e:
        return False, str(e)


def get_package_from_path(file_path: str, repo_root: str) -> str:
    """
    Get Go package path from file path.
    
    Args:
        file_path: Path to Go file
        repo_root: Repository root path
        
    Returns:
        Go package import path
    """
    relative = os.path.relpath(file_path, repo_root)
    directory = os.path.dirname(relative)
    return "./" + directory if directory else "."


def ensure_test_imports(content: str, needed_imports: list[str]) -> str:
    """
    Ensure required imports are present in test file.
    
    Args:
        content: Go file content
        needed_imports: List of required imports
        
    Returns:
        Modified content with imports added if needed
    """
    import re
    
    # Check for existing imports
    existing = set()
    import_match = re.search(r'import\s*\(([^)]+)\)', content, re.DOTALL)
    if import_match:
        import_block = import_match.group(1)
        for line in import_block.split('\n'):
            line = line.strip().strip('"')
            if line:
                existing.add(line)
    
    # Find missing imports
    missing = [imp for imp in needed_imports if imp not in existing]
    
    if not missing:
        return content
    
    # Add missing imports
    if import_match:
        # Add to existing import block
        new_imports = '\n'.join(f'\t"{imp}"' for imp in missing)
        new_block = import_match.group(1) + "\n" + new_imports
        content = content.replace(import_match.group(1), new_block)
    else:
        # Create new import block after package declaration
        pkg_match = re.search(r'^package\s+\w+\s*\n', content, re.MULTILINE)
        if pkg_match:
            import_stmt = "import (\n" + '\n'.join(f'\t"{imp}"' for imp in missing) + "\n)\n\n"
            insert_pos = pkg_match.end()
            content = content[:insert_pos] + "\n" + import_stmt + content[insert_pos:]
    
    return content


def validate_test_file_syntax(content: str) -> Tuple[bool, Optional[str]]:
    """
    Basic syntax validation for Go test file.
    
    Args:
        content: Go file content
        
    Returns:
        Tuple of (valid, error_message)
    """
    import re
    
    # Check for package declaration
    if not re.search(r'^package\s+\w+', content, re.MULTILINE):
        return False, "Missing package declaration"
    
    # Check for balanced braces
    open_braces = content.count('{')
    close_braces = content.count('}')
    if open_braces != close_braces:
        return False, f"Unbalanced braces: {open_braces} open, {close_braces} close"
    
    # Check for test functions
    if not re.search(r'func\s+Test\w+\s*\(', content):
        return False, "No test functions found"
    
    return True, None

