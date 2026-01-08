#!/usr/bin/env python3
"""
Script to analyze existing test coverage for Go files.

This script:
1. Parses existing test files to identify test functions
2. Maps test functions to source functions
3. Identifies coverage gaps
4. Generates a comprehensive report

Usage:
    python scripts/analyze_existing_tests.py --source=/path/to/source.go --test=/path/to/test.go
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple


def extract_functions_from_source(source_file: Path) -> List[str]:
    """
    Extract function names from a Go source file.
    
    Args:
        source_file: Path to Go source file
        
    Returns:
        List of function names
    """
    functions = []
    
    try:
        content = source_file.read_text(encoding="utf-8")
        
        # Pattern for Go function definitions
        # Matches: func FunctionName(...) or func (receiver) FunctionName(...)
        func_pattern = r'^func\s+(?:\([^)]+\)\s+)?(\w+)\s*\('
        
        for line in content.split("\n"):
            match = re.match(func_pattern, line.strip())
            if match:
                func_name = match.group(1)
                functions.append(func_name)
                
    except Exception as e:
        print(f"❌ Error reading source file: {e}", file=sys.stderr)
        
    return functions


def extract_test_functions(test_file: Path) -> Dict[str, List[str]]:
    """
    Extract test functions from a Go test file.
    
    Args:
        test_file: Path to Go test file
        
    Returns:
        Dict mapping test function names to their descriptions
    """
    tests = {}
    
    try:
        content = test_file.read_text(encoding="utf-8")
        
        # Pattern for Go test functions
        test_pattern = r'^func\s+(Test\w+)\s*\(t\s+\*testing\.T\)'
        
        for line in content.split("\n"):
            match = re.match(test_pattern, line.strip())
            if match:
                test_name = match.group(1)
                tests[test_name] = []
                
    except FileNotFoundError:
        print(f"⚠️  Test file not found: {test_file}", file=sys.stderr)
    except Exception as e:
        print(f"❌ Error reading test file: {e}", file=sys.stderr)
        
    return tests


def map_tests_to_functions(
    source_functions: List[str],
    test_functions: Dict[str, List[str]]
) -> Tuple[Dict[str, List[str]], List[str]]:
    """
    Map test functions to source functions.
    
    Args:
        source_functions: List of function names from source
        test_functions: Dict of test function names
        
    Returns:
        Tuple of (coverage_map, untested_functions)
    """
    coverage_map = {func: [] for func in source_functions}
    
    for test_name in test_functions.keys():
        # Try to match test name to source function
        # Common patterns:
        # Test_FunctionName, TestFunctionName, Test_functionName_scenario
        
        for func_name in source_functions:
            # Case-insensitive match and handle underscores
            test_name_normalized = test_name.lower().replace("_", "")
            func_name_normalized = func_name.lower()
            
            if func_name_normalized in test_name_normalized:
                coverage_map[func_name].append(test_name)
                
    # Find untested functions
    untested = [func for func, tests in coverage_map.items() if not tests]
    
    return coverage_map, untested


def analyze_conditional_branches(source_file: Path, function_name: str) -> List[str]:
    """
    Analyze conditional branches in a specific function.
    
    Args:
        source_file: Path to source file
        function_name: Name of function to analyze
        
    Returns:
        List of conditional branch descriptions
    """
    branches = []
    
    try:
        content = source_file.read_text(encoding="utf-8")
        
        # Find the function
        func_pattern = rf'^func\s+(?:\([^)]+\)\s+)?{re.escape(function_name)}\s*\('
        in_function = False
        brace_count = 0
        function_lines = []
        
        for line in content.split("\n"):
            if not in_function:
                if re.match(func_pattern, line.strip()):
                    in_function = True
                    function_lines.append(line)
                    brace_count += line.count("{") - line.count("}")
            else:
                function_lines.append(line)
                brace_count += line.count("{") - line.count("}")
                if brace_count == 0:
                    break
                    
        # Analyze function for conditionals
        function_code = "\n".join(function_lines)
        
        # Count if statements
        if_count = len(re.findall(r'\bif\b', function_code))
        if if_count > 0:
            branches.append(f"{if_count} if statement(s)")
            
        # Count switch statements
        switch_count = len(re.findall(r'\bswitch\b', function_code))
        if switch_count > 0:
            branches.append(f"{switch_count} switch statement(s)")
            
        # Count for loops
        for_count = len(re.findall(r'\bfor\b', function_code))
        if for_count > 0:
            branches.append(f"{for_count} for loop(s)")
            
        # Look for error handling
        error_checks = len(re.findall(r'if.*err\s*!=\s*nil', function_code))
        if error_checks > 0:
            branches.append(f"{error_checks} error check(s)")
            
    except Exception as e:
        print(f"❌ Error analyzing function: {e}", file=sys.stderr)
        
    return branches


def generate_report(
    source_file: Path,
    test_file: Path,
    source_functions: List[str],
    test_functions: Dict[str, List[str]],
    coverage_map: Dict[str, List[str]],
    untested_functions: List[str]
) -> str:
    """Generate a comprehensive coverage report."""
    
    report_lines = []
    report_lines.append("=" * 80)
    report_lines.append("📊 TEST COVERAGE ANALYSIS REPORT")
    report_lines.append("=" * 80)
    report_lines.append("")
    
    # Files analyzed
    report_lines.append("📁 Files Analyzed:")
    report_lines.append(f"   Source: {source_file}")
    report_lines.append(f"   Tests:  {test_file}")
    report_lines.append("")
    
    # Summary statistics
    total_functions = len(source_functions)
    tested_functions = total_functions - len(untested_functions)
    coverage_percent = (tested_functions / total_functions * 100) if total_functions > 0 else 0
    
    report_lines.append("📈 Summary:")
    report_lines.append(f"   Total Functions:    {total_functions}")
    report_lines.append(f"   Tested Functions:   {tested_functions}")
    report_lines.append(f"   Untested Functions: {len(untested_functions)}")
    report_lines.append(f"   Coverage:           {coverage_percent:.1f}%")
    report_lines.append(f"   Total Tests:        {len(test_functions)}")
    report_lines.append("")
    
    # Detailed coverage map
    if coverage_map:
        report_lines.append("🔍 Detailed Coverage Map:")
        report_lines.append("")
        
        for func_name in sorted(source_functions):
            tests = coverage_map[func_name]
            if tests:
                report_lines.append(f"   ✅ {func_name}")
                for test in tests:
                    report_lines.append(f"      └─ {test}")
            else:
                report_lines.append(f"   ❌ {func_name} [NO TESTS]")
                
                # Analyze complexity
                branches = analyze_conditional_branches(source_file, func_name)
                if branches:
                    report_lines.append(f"      Complexity: {', '.join(branches)}")
                    
            report_lines.append("")
            
    # Priority recommendations
    if untested_functions:
        report_lines.append("🎯 Recommended Testing Priorities:")
        report_lines.append("")
        
        # Prioritize by complexity
        func_complexity = []
        for func in untested_functions:
            branches = analyze_conditional_branches(source_file, func)
            complexity = len(branches)
            func_complexity.append((func, complexity, branches))
            
        # Sort by complexity (descending)
        func_complexity.sort(key=lambda x: x[1], reverse=True)
        
        for i, (func, complexity, branches) in enumerate(func_complexity, 1):
            report_lines.append(f"   {i}. {func}")
            if branches:
                report_lines.append(f"      Complexity: {', '.join(branches)}")
            else:
                report_lines.append("      Complexity: Simple function")
            report_lines.append("")
            
    # Coverage gaps
    report_lines.append("🔴 Coverage Gaps:")
    report_lines.append("")
    if untested_functions:
        for func in untested_functions:
            report_lines.append(f"   • {func}")
    else:
        report_lines.append("   ✨ No coverage gaps! All functions have tests.")
    report_lines.append("")
    
    report_lines.append("=" * 80)
    
    return "\n".join(report_lines)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Analyze test coverage for Go files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # Analyze placeOrderController
    python scripts/analyze_existing_tests.py \\
        --source=/Users/Yash.Goyal/amx-core/api/v5/order.go \\
        --test=/Users/Yash.Goyal/amx-core/api/v5/orders_test.go
        
    # Save report to file
    python scripts/analyze_existing_tests.py \\
        --source=/path/to/source.go \\
        --test=/path/to/test.go \\
        --output=coverage_report.txt
        """
    )
    
    parser.add_argument(
        "--source",
        required=True,
        help="Path to Go source file"
    )
    parser.add_argument(
        "--test",
        required=True,
        help="Path to Go test file"
    )
    parser.add_argument(
        "--output",
        help="Output file for report (optional, prints to stdout if not provided)"
    )
    parser.add_argument(
        "--function",
        help="Analyze specific function only (optional)"
    )
    
    args = parser.parse_args()
    
    # Validate paths
    source_file = Path(args.source)
    test_file = Path(args.test)
    
    if not source_file.exists():
        print(f"❌ Source file not found: {source_file}", file=sys.stderr)
        sys.exit(1)
        
    # Extract functions
    print("🔍 Analyzing source file...")
    source_functions = extract_functions_from_source(source_file)
    
    if args.function:
        # Filter to specific function
        if args.function in source_functions:
            source_functions = [args.function]
        else:
            print(f"❌ Function '{args.function}' not found in source file", file=sys.stderr)
            sys.exit(1)
    
    print(f"   Found {len(source_functions)} function(s)")
    
    # Extract tests
    print("🔍 Analyzing test file...")
    test_functions = extract_test_functions(test_file)
    print(f"   Found {len(test_functions)} test(s)")
    
    # Map tests to functions
    print("🔗 Mapping tests to functions...")
    coverage_map, untested_functions = map_tests_to_functions(
        source_functions,
        test_functions
    )
    
    # Generate report
    print("📝 Generating report...\n")
    report = generate_report(
        source_file,
        test_file,
        source_functions,
        test_functions,
        coverage_map,
        untested_functions
    )
    
    # Output report
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(report)
        print(f"✅ Report saved to: {output_path}")
    else:
        print(report)


if __name__ == "__main__":
    main()

