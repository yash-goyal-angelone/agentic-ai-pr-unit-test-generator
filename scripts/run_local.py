#!/usr/bin/env python3
"""
Script to run test generation locally without the server.

Usage:
    python scripts/run_local.py --pr-url https://github.com/owner/repo/pull/123
    python scripts/run_local.py --pr-url owner/repo#123
"""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents.graph import run_workflow
from src.agents.state import WorkflowStatus


def main():
    parser = argparse.ArgumentParser(
        description="Run test generation locally for a GitHub PR"
    )
    parser.add_argument(
        "--pr-url",
        type=str,
        required=True,
        help="GitHub PR URL (full URL or owner/repo#number format)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file for results JSON (optional)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed execution log",
    )

    args = parser.parse_args()

    print(f"🧪 Auto Test Generator")
    print(f"=" * 50)
    print(f"PR URL: {args.pr_url}")
    print()

    # Run the workflow
    print("Starting test generation workflow...")
    print()

    try:
        final_state = run_workflow(args.pr_url)

        # Print results
        print()
        print("=" * 50)
        print("RESULTS")
        print("=" * 50)
        print()

        if final_state.status == WorkflowStatus.SUCCESS:
            print("✅ Test generation completed successfully!")
        elif final_state.status == WorkflowStatus.PARTIAL_SUCCESS:
            print("⚠️ Test generation completed with warnings")
        else:
            print("❌ Test generation failed")

        print()

        # PR Info
        if final_state.pr_info:
            print(f"📋 PR #{final_state.pr_info.pr_number}: {final_state.pr_info.title}")
            print(f"   Branch: {final_state.pr_info.head_branch}")
            print(f"   Changed files: {len(final_state.pr_info.changed_files)}")

        # Generated Tests
        if final_state.generated_tests:
            print()
            print(f"📝 Generated {len(final_state.generated_tests)} test file(s):")
            for test in final_state.generated_tests:
                print(f"   - {test.file_path}")
                print(f"     Functions: {', '.join(test.functions_tested)}")

        # Created PR
        if final_state.created_pr:
            print()
            print(f"🔗 Created PR: {final_state.created_pr.pr_url}")

        # Error message
        if final_state.error_message:
            print()
            print(f"⚠️ Message: {final_state.error_message}")

        # Verbose execution log
        if args.verbose and final_state.execution_log:
            print()
            print("📜 Execution Log:")
            for entry in final_state.execution_log:
                print(f"   [{entry['timestamp']}] {entry['node']}: {entry['event']}")
                if entry.get('details'):
                    print(f"      {entry['details']}")

        # Save output if requested
        if args.output:
            output_path = Path(args.output)
            
            # Convert state to serializable dict
            result = {
                "status": final_state.status.value,
                "pr_url": final_state.pr_url,
                "error_message": final_state.error_message,
                "generated_tests": [
                    {
                        "file_path": t.file_path,
                        "functions_tested": t.functions_tested,
                        "content": t.content,
                    }
                    for t in final_state.generated_tests
                ],
                "created_pr": (
                    {
                        "number": final_state.created_pr.pr_number,
                        "url": final_state.created_pr.pr_url,
                        "title": final_state.created_pr.title,
                    }
                    if final_state.created_pr
                    else None
                ),
                "execution_log": final_state.execution_log,
            }
            
            with open(output_path, "w") as f:
                json.dump(result, f, indent=2)
            
            print()
            print(f"💾 Results saved to: {output_path}")

    except Exception as e:
        print()
        print(f"❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

