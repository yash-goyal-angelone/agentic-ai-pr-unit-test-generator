#!/usr/bin/env python3
"""
Test script to verify Go binary can be found.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.nodes.test_executor import find_go_binary


def main():
    print("=" * 80)
    print("🔍 GO BINARY DETECTION TEST".center(80))
    print("=" * 80 + "\n")
    
    # Test 1: Check PATH
    print("1️⃣  Checking system PATH:")
    print(f"   PATH: {os.environ.get('PATH', 'NOT SET')[:100]}...\n")
    
    # Test 2: Try shutil.which
    print("2️⃣  Trying shutil.which('go'):")
    which_result = shutil.which("go")
    if which_result:
        print(f"   ✅ Found: {which_result}")
    else:
        print("   ❌ Not found in PATH\n")
    
    # Test 3: Check common locations
    print("3️⃣  Checking common Go installation locations:")
    common_paths = [
        "/usr/local/go/bin/go",
        "/opt/homebrew/bin/go",
        "/usr/bin/go",
        os.path.expanduser("~/go/bin/go"),
        "/usr/local/bin/go",
    ]
    
    for path in common_paths:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            print(f"   ✅ {path}")
        else:
            print(f"   ❌ {path}")
    
    print()
    
    # Test 4: Use our find_go_binary function
    print("4️⃣  Using find_go_binary() function:")
    go_binary = find_go_binary()
    if go_binary:
        print(f"   ✅ Found: {go_binary}\n")
        
        # Test 5: Try to run it
        print("5️⃣  Testing go version:")
        try:
            result = subprocess.run(
                [go_binary, "version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                print(f"   ✅ {result.stdout.strip()}")
            else:
                print(f"   ❌ Command failed: {result.stderr}")
        except Exception as e:
            print(f"   ❌ Error running go: {e}")
    else:
        print("   ❌ Go binary not found!\n")
        
        print("📋 INSTALLATION INSTRUCTIONS:")
        print("-" * 80)
        print("macOS:")
        print("  brew install go")
        print("\nLinux (Ubuntu/Debian):")
        print("  sudo apt update && sudo apt install golang-go")
        print("\nLinux (RHEL/CentOS):")
        print("  sudo yum install golang")
        print("\nManual installation:")
        print("  1. Download from https://go.dev/dl/")
        print("  2. Extract to /usr/local/go")
        print("  3. Add /usr/local/go/bin to PATH")
    
    print("\n" + "=" * 80)
    print(("✅ GO FOUND" if go_binary else "❌ GO NOT FOUND").center(80))
    print("=" * 80 + "\n")
    
    return 0 if go_binary else 1


if __name__ == "__main__":
    sys.exit(main())

