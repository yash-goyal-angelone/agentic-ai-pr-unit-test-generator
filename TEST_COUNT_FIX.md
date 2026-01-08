# Test Count Bug Fix

## Problem

The system was reporting **5 tests** when only **2 test functions** actually existed in the generated test files.

## Root Cause

In `test_report_poster.py` (lines 438-470), the code was using **regex pattern matching** on the source code to count test functions:

```python
# OLD (BUGGY) CODE:
test_funcs = re.findall(r'(?:^|\n)func\s+(Test\w+)\s*\(', test_file.content)
```

### Why This Failed

This regex pattern had multiple issues:

1. **No parameter validation**: Matched ANY function starting with "Test", not just valid test functions with `*testing.T` parameter
2. **Matched commented code**: Counted functions in comments like `// func TestOld(`
3. **Matched helper functions**: Counted `func TestHelper_Something()` 
4. **Matched documentation**: Counted example functions in file header comments

### Example of False Positives

The regex would incorrectly count:
```go
// Example from documentation:
// func TestExample(t *testing.T) { ... }  ← COUNTED (but it's a comment!)

func TestHelper_BuildRequest() Request { ... }  ← COUNTED (but not a test!)

/*
func TestOldImplementation(t *testing.T) { ... }  ← COUNTED (but commented out!)
*/

func Test_ActualTest(t *testing.T) { ... }  ← COUNTED (correct!)
func Test_AnotherTest(t *testing.T) { ... }  ← COUNTED (correct!)
```

**Result**: 5 matches (3 false positives + 2 real tests) instead of 2 actual tests.

## Solution

**Use the actual test execution output as the single source of truth.**

### What Changed

1. **Removed regex-based counting** from test_report_poster.py (deleted ~50 lines)
2. **Use `go test -v` output parsing** as the only source of test counts
3. **Improved `parse_test_output_for_stats()`** to accurately count top-level test functions

### How It Works Now

```python
# NEW (CORRECT) APPROACH:
# 1. Run go test -v
# 2. Parse the actual output:
#    === RUN   Test_ActualTest
#    --- PASS: Test_ActualTest (0.00s)
#    === RUN   Test_AnotherTest  
#    --- PASS: Test_AnotherTest (0.00s)
# 3. Count only top-level test functions (not subtests)
```

### Key Changes in `parse_test_output_for_stats()`

```python
# Find all tests that were RUN
run_pattern = r"=== RUN\s+(\S+)"
all_tests = re.findall(run_pattern, output)

# Extract only TOP-LEVEL tests (no subtests)
# Subtests have format: TestName/subtest_name
top_level_tests = set()
for test in all_tests:
    top_level = test.split('/')[0]  # Get base test name
    top_level_tests.add(top_level)

# Count results using set intersection
stats.passed = len(top_level_tests & passed_top_level)
stats.failed = len(top_level_tests & failed_top_level)
stats.total = stats.passed + stats.failed + stats.skipped
```

## Benefits

✅ **Accurate counts**: Only counts actual test functions that Go executes  
✅ **No false positives**: Ignores comments, helpers, and documentation  
✅ **Handles subtests correctly**: `TestFoo/subtest1` counts as 1 test (TestFoo)  
✅ **Single source of truth**: Uses go test output, not regex parsing  
✅ **Consistent everywhere**: Same count in executor and reporter  

## Testing

To verify the fix:

1. Check the generated test file - count `func Test` with `*testing.T` parameter
2. Run `go test -v` and count the `=== RUN` lines (without subtests)
3. Check the PR comment - should show the correct count

The counts should match across all three.

## Files Modified

- `src/nodes/test_report_poster.py`:
  - Removed regex-based test counting (lines 438-470)
  - Improved `parse_test_output_for_stats()` function
  - Added clear comments about using go test output as source of truth
  - Simplified fallback logic for compilation failures

## Prevention

Added comment to prevent future regressions:

```python
# ⚠️ IMPORTANT: Use actual test execution results for counting
# We parse go test -v output to count individual test functions.
# This is the ONLY source of truth for test counts.
# DO NOT count test functions from source code with regex - it's unreliable!
```

