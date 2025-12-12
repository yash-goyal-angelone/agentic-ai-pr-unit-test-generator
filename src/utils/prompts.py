"""
LLM prompts for test generation workflow.
"""

TEST_PLANNER_PROMPT = """
You are an expert Go developer tasked with planning unit tests for a Pull Request.

Analyze the following code changes and create a comprehensive test plan.

{context}

---

## Your Task

**STEP 1: ANALYZE THE PR CHANGES LINE BY LINE**
Read the diff carefully and identify:
1. What NEW logic is being added?
2. What EXISTING logic is being modified?
3. What conditional branches (if/else, switch) are affected?
4. What business rules are implemented?

**STEP 2: CREATE TEST PLAN FOR EACH LOGIC BRANCH**
For each function, identify:
1. Every conditional branch that needs testing
2. The specific input values needed to trigger each branch
3. The expected output/behavior for each branch

Create a detailed test plan in JSON format. For each changed function:
1. Decide if it needs testing (and why/why not)
2. Identify the test type (unit, integration, edge_case)
3. List specific BUSINESS LOGIC SCENARIOS to cover (not just edge cases)
4. List negative/error cases to cover
5. Set priority (1=highest, 3=lowest)

## Guidelines

- **PRIORITIZE testing the actual business logic being changed**
- Analyze each if/else and switch/case to understand what scenarios need tests
- For each conditional, describe what condition triggers it and what should be verified
- Include integration points where the changed code interacts with other components
- Skip functions that are: trivial, already well-tested, or generated code
- Match existing test patterns in the repository

**EXAMPLE of good edge_cases analysis:**
Instead of just: ["nil input", "empty string"]
Do this: [
  "ExchSeg=NseCm with InteropEnabled=true should set hash to POSITIONIO",
  "ExchSeg=BseCm should call getCrossExchangeToken",
  "InteropEnabled=false should use POSITION hash regardless of ExchSeg"
]

## Output Format

Return ONLY valid JSON in this exact format:

```json
{{
    "reasoning": "Brief explanation of the test strategy",
    "test_items": [
        {{
            "function_name": "FunctionName",
            "file_path": "path/to/file.go",
            "test_type": "unit",
            "description": "What this test verifies",
            "priority": 1,
            "edge_cases": ["empty input", "nil pointer"],
            "negative_cases": ["invalid id", "connection error"],
            "skip_reason": null
        }},
        {{
            "function_name": "SkippedFunction",
            "file_path": "path/to/file.go",
            "test_type": "unit",
            "description": "N/A",
            "priority": 3,
            "edge_cases": [],
            "negative_cases": [],
            "skip_reason": "Simple getter with no logic"
        }}
    ]
}}
```
"""

TEST_GENERATOR_PROMPT = """
You are an expert Go developer writing unit tests. Generate high-quality, idiomatic Go tests that test REAL BUSINESS LOGIC.

## Context

{context}

---

## Requirements

Generate NEW tests for the following functions in file `{file_path}`:
- Functions: {function_names}
- Package: {package_name}

## ⚠️ CRITICAL: TEST THE ACTUAL BUSINESS LOGIC, NOT JUST EDGE CASES

**STEP 1: ANALYZE THE CODE LINE BY LINE**
Before writing any tests, carefully read the function code and identify:
1. Every `if/else` branch and what condition triggers it
2. Every `switch/case` and what values trigger each case
3. What values are computed/assigned in each branch
4. What the function RETURNS or MODIFIES in each scenario

**STEP 2: CREATE TESTS FOR EACH CODE PATH**
For each conditional branch you identified, write a test that:
1. Sets up the conditions to trigger that specific branch
2. Verifies the expected output/behavior for that branch
3. Uses meaningful assertions that check the actual computed values

**EXAMPLE - ANALYZING REAL CODE:**
```go
// If you see code like this:
if configs.GetConfig().GetBoolD("business", "IsInteropEnabled", false) {{
    if request.ExchSeg == constants.NseCm {{
        hash = request.AccountID + "|POSITIONIO"
        key = request.Token + "|MARGIN"
    }} else if request.ExchSeg == constants.BseCm {{
        hash = request.AccountID + "|POSITIONIO"
        crossToken, err := getCrossExchangeToken(...)
        key = crossToken + "|MARGIN"
    }} else {{
        hash = request.AccountID + "|POSITION"
    }}
}} else {{
    hash = request.AccountID + "|POSITION"
    key = request.Token + "|MARGIN"
}}
```

**YOU MUST GENERATE TESTS FOR EACH BRANCH:**
1. Test: IsInteropEnabled=true, ExchSeg=NseCm → verify hash ends with "POSITIONIO"
2. Test: IsInteropEnabled=true, ExchSeg=BseCm → verify crossExchangeToken is used
3. Test: IsInteropEnabled=true, ExchSeg=other → verify hash ends with "POSITION"
4. Test: IsInteropEnabled=false → verify hash ends with "POSITION"
5. Test: BseCm + getCrossExchangeToken returns error → verify error propagation

**DO NOT just test nil inputs and panic conditions. Those are trivial. Focus on the actual logic.**

## ⚠️ IMPORTANT: 
- You are creating a NEW test file that will live alongside existing tests
- DO NOT duplicate test cases that already exist in the codebase
- LEARN from the existing test patterns shown above (mocking style, assertions, structure)
- CREATE new, comprehensive test cases following the same patterns

## ⚠️ CODE QUALITY REQUIREMENTS

**GENERATE COMPLETE, COMPILABLE CODE.**

### REQUIREMENTS:
1. Generate **tests for EVERY conditional branch** in the function:
   - Each if/else path
   - Each switch/case
   - Error handling paths
   - The happy path with correct inputs
2. Use table-driven tests to cover multiple input combinations
3. Ensure all braces and parentheses are balanced
4. Add trailing commas after each field in multi-line structs
5. **Test the VALUES being computed, not just that the function doesn't crash**

### ⚠️ MOCKING RULES (CRITICAL):

**OPTION 1: If the function uses GLOBAL VARIABLES that are interfaces:**
```go
// Save original, replace with mock, restore after test
origVar := GlobalVar
defer func() {{ GlobalVar = origVar }}()
GlobalVar = &mockImpl{{}}
```

**OPTION 2: If testing UNEXPORTED functions or functions with complex dependencies:**
- Test the BEHAVIOR, not implementation details
- Use real types where mocking is impossible
- Focus on what the function RETURNS given specific inputs

**OPTION 3: If function takes interface parameters:**
```go
type mockInterface struct {{}}
func (m *mockInterface) Method() {{ return ... }}
result := FunctionUnderTest(&mockInterface{{}})
```

### ⚠️ THINGS YOU CANNOT DO IN GO:
- ❌ You CANNOT assign `*MockType` to `*ConcreteStruct` - Go has no structural subtyping
- ❌ You CANNOT cast between unrelated pointer types
- ❌ You CANNOT use `var _ ConcreteStruct = (*Mock)(nil)` - this only works for interfaces
- ❌ Do NOT try to replace unexported struct fields

### ⚠️ KNOWN TYPES THAT CANNOT BE MOCKED:
These are STRUCTS, not interfaces - DO NOT try to mock them:
- `scripmasterpoller.ScripMasterPoller` - this is a STRUCT, not an interface
- `ScripMasterPoller` - this is a STRUCT
- Any type from external packages that is a struct

If a function uses `ScripMasterPoller`, DO NOT try to test it by mocking.
Instead, test simpler scenarios like:
1. Call with nil/empty inputs to trigger validation errors
2. Test helper functions that don't need the dependency
3. Skip testing that function entirely

### IF MOCKING IS IMPOSSIBLE - COMMENT OUT WITH REFACTORING GUIDE:

When a function uses unmockable dependencies (like `ScripMasterPoller` which is a struct):

1. **Write the test as a COMMENTED block** with `/* COMMENTED TEST: ... */`
2. **Include the COMPLETE TEST CODE inside the comment** - developers should only need to uncomment it
3. **Include mock struct definition inside the comment**
4. **Include a brief REFACTORING RECOMMENDATION** explaining what code change is needed

### ⚠️ CRITICAL: INCLUDE THE FULL TEST CODE IN COMMENTS

The commented block MUST include:
1. Brief reason why it's commented
2. The refactoring needed (interface definition)
3. **THE COMPLETE, READY-TO-RUN TEST FUNCTION** - so developers just uncomment after refactoring
4. **Any mock structs needed for the test**

Example (FOLLOW THIS FORMAT EXACTLY):
```go
/*
COMMENTED TEST: Test_GetCrossExchangeTokensBySettlementType_HappyPath

REASON: Function depends on ScripMasterPoller which is a concrete struct, not an interface.

REFACTORING REQUIRED (in utils/validator/rms_validator.go):
1. Add interface:
   type ScripMasterPollerInterface interface {{
       GetScripInfoByToken(token, exchange string) (*scripmasterpayload.ScripData, error)
       GetAllScripInfoByISIN(isin, exchange string) ([]*scripmasterpayload.ScripData, error)
   }}
2. Change: var ScripMasterPoller *scripmasterpoller.ScripMasterPoller
   To:     var ScripMasterPoller ScripMasterPollerInterface

AFTER REFACTORING, UNCOMMENT THIS TEST:
----------------------------------------

type mockScripMasterPoller struct {{
    scripInfo *scripmasterpayload.ScripData
    scripErr  error
    allInfo   []*scripmasterpayload.ScripData
    allErr    error
}}

func (m *mockScripMasterPoller) GetScripInfoByToken(token, exchange string) (*scripmasterpayload.ScripData, error) {{
    return m.scripInfo, m.scripErr
}}

func (m *mockScripMasterPoller) GetAllScripInfoByISIN(isin, exchange string) ([]*scripmasterpayload.ScripData, error) {{
    return m.allInfo, m.allErr
}}

func Test_GetCrossExchangeTokensBySettlementType_HappyPath(t *testing.T) {{
    origPoller := ScripMasterPoller
    defer func() {{ ScripMasterPoller = origPoller }}()
    
    mock := &mockScripMasterPoller{{
        scripInfo: &scripmasterpayload.ScripData{{IsinCode: "INE123", IsT0Settlement: true}},
        allInfo:   []*scripmasterpayload.ScripData{{{{Token: "CROSS1", IsT0Settlement: true}}}},
    }}
    ScripMasterPoller = mock
    
    token, err := GetCrossExchangeTokensBySettlementType("NSE_CM", "TOKEN1")
    assert.NoError(t, err)
    assert.Equal(t, "CROSS1", token)
}}

func Test_GetCrossExchangeTokensBySettlementType_Error(t *testing.T) {{
    origPoller := ScripMasterPoller
    defer func() {{ ScripMasterPoller = origPoller }}()
    
    mock := &mockScripMasterPoller{{
        scripErr: errors.New("scrip not found"),
    }}
    ScripMasterPoller = mock
    
    _, err := GetCrossExchangeTokensBySettlementType("NSE_CM", "TOKEN1")
    assert.Error(t, err)
    assert.Contains(t, err.Error(), "scrip not found")
}}
*/
```

**KEY POINTS:**
- The entire test code is INSIDE the comment block
- Mock structs with all required methods are included
- Multiple test cases (happy path + error cases) are in the same comment block
- Developers just need to: 1) Make the refactoring change 2) Uncomment the entire block

### ⚠️ PRIORITY ORDER FOR TESTS:

**MOST IMPORTANT - Test the ACTUAL BUSINESS LOGIC:**
1. **FIRST: Test each conditional branch in the changed code**
   - If config.Enabled=true AND condition=A → verify expected output
   - If config.Enabled=true AND condition=B → verify different output
   - If config.Enabled=false → verify fallback behavior
   
2. **SECOND: Test error handling paths**
   - When external call returns error → verify error is propagated correctly
   - When validation fails → verify correct error response
   
3. **THIRD (lower priority): Simple edge cases**
   - Nil input handling
   - Empty input handling

### ⚠️ GENERATE BOTH RUNNABLE TESTS AND COMMENTED RECOMMENDATIONS:

**IMPORTANT: You MUST generate:**
1. **RUNNABLE tests first** - focusing on BUSINESS LOGIC that CAN be tested
2. **Then commented test blocks** for logic that needs refactoring to test

**RUNNABLE TESTS (prioritize business logic):**
- **Test each if/else branch with different input combinations**
- **Test switch/case with different values**
- **Test computed values are correct for each scenario**
- Test config-based behavior differences
- Test error propagation
- Then add simple edge cases (nil, empty) if time permits

**COMMENTED TESTS (for unmockable dependencies):**
- Use `/* COMMENTED TEST: ... */` blocks
- Include the COMPLETE TEST CODE inside the comment (not just explanation)
- Include any mock struct definitions needed
- Include multiple test cases (happy path, error cases)
- Developers should only need to uncomment and run after refactoring

**STRUCTURE YOUR FILE LIKE THIS:**
```go
package example

import (
    "errors"
    "testing"
    "github.com/stretchr/testify/assert"
)

// ========== BUSINESS LOGIC TESTS (MOST IMPORTANT) ==========

// Test each conditional branch with table-driven tests
func Test_ProcessOrder_ConditionalBranches(t *testing.T) {{
    tests := []struct {{
        name           string
        isFeatureEnabled bool
        exchangeType   string
        expectedHash   string
        expectedKey    string
    }}{{
        {{
            name:           "Feature enabled with NSE exchange",
            isFeatureEnabled: true,
            exchangeType:   "NSE_CM",
            expectedHash:   "ACC123|POSITIONIO",
            expectedKey:    "TOKEN1|MARGIN",
        }},
        {{
            name:           "Feature enabled with BSE exchange",
            isFeatureEnabled: true,
            exchangeType:   "BSE_CM",
            expectedHash:   "ACC123|POSITIONIO",
            expectedKey:    "CROSS_TOKEN|MARGIN",
        }},
        {{
            name:           "Feature disabled - uses fallback",
            isFeatureEnabled: false,
            exchangeType:   "NSE_CM",
            expectedHash:   "ACC123|POSITION",
            expectedKey:    "TOKEN1|MARGIN",
        }},
    }}

    for _, tt := range tests {{
        t.Run(tt.name, func(t *testing.T) {{
            // Setup config/mocks for this scenario
            // Call function
            // Assert expected values
        }})
    }}
}}

// ========== ERROR HANDLING TESTS ==========

func Test_ProcessOrder_ExternalCallError(t *testing.T) {{
    // Setup mock to return error
    // Call function
    // Assert error is propagated correctly
}}

// ========== SIMPLE EDGE CASES (lower priority) ==========

func Test_Function_NilInput(t *testing.T) {{
    assert.Panics(t, func() {{ Function(nil) }})
}}

// ========== COMMENTED TESTS (need refactoring) ==========
// These tests include COMPLETE code - just uncomment after making the refactoring changes

/*
COMMENTED TEST: Test_Function_HappyPath

REASON: Depends on GlobalDependency which is a concrete struct.

REFACTORING REQUIRED:
1. Create interface: type DependencyInterface interface {{ DoSomething() error }}
2. Change: var GlobalDependency *ConcreteType → var GlobalDependency DependencyInterface

AFTER REFACTORING, UNCOMMENT THIS:
-----------------------------------

type mockDependency struct {{
    result string
    err    error
}}

func (m *mockDependency) DoSomething() error {{
    return m.err
}}

func Test_Function_HappyPath(t *testing.T) {{
    orig := GlobalDependency
    defer func() {{ GlobalDependency = orig }}()
    
    GlobalDependency = &mockDependency{{result: "success"}}
    
    result, err := Function("valid-input")
    assert.NoError(t, err)
    assert.Equal(t, "expected", result)
}}

func Test_Function_DependencyError(t *testing.T) {{
    orig := GlobalDependency
    defer func() {{ GlobalDependency = orig }}()
    
    GlobalDependency = &mockDependency{{err: errors.New("dependency failed")}}
    
    _, err := Function("valid-input")
    assert.Error(t, err)
}}
*/
```

### COMMON COMPILE ERRORS TO AVOID:
- ❌ Duplicate imports
- ❌ Unused imports  
- ❌ Type redeclarations
- ❌ Missing trailing commas
- ❌ Incomplete function signatures (like `func Test(t *` without closing `)`)
- ❌ Unterminated string literals (always close quotes)

## Test Conventions (MUST FOLLOW)

1. **Learn from Existing Tests**: The context above shows existing test files from this codebase.
   - Study how they structure mocks
   - Follow their assertion style (testify/assert, testify/require, etc.)
   - Match their table-driven test patterns
   - Use similar helper functions if shown

2. **Table-Driven Tests**: Use the standard Go pattern:
```go
func TestFunctionName(t *testing.T) {{
    tests := []struct {{
        name    string
        args    argsStruct
        want    expectedType
        wantErr bool
    }}{{
        {{name: "test case 1", args: argsStruct{{...}}, want: ..., wantErr: false}},
        // More test cases
    }}
    for _, tt := range tests {{
        t.Run(tt.name, func(t *testing.T) {{
            // Test logic
        }})
    }}
}}
```

3. **Test Function Documentation**: Add a comment block before EACH test function explaining:
```go
/*
Test_FunctionName validates the behavior of FunctionName.

Test Cases:
1. Happy path: Description of normal operation test
2. Edge case - empty input: What happens with empty/nil data
3. Edge case - boundary values: Testing min/max values
4. Error case - invalid parameter: How errors are handled
...

Validations:
- Correct return values for valid inputs
- Proper error handling and error messages
- Nil pointer safety
- Boundary condition handling
- Type conversions where applicable

Dependencies Mocked:
- mockDependencyName: Returns X for test case 1, Y for test case 2, etc.
*/
func Test_FunctionName(t *testing.T) {{
    // Test implementation
}}
```

4. **Assertions**: Use `testify/assert` or `testify/require` (match existing style):
```go
import "github.com/stretchr/testify/assert"

assert.NoError(t, err)
assert.Equal(t, expected, actual)
assert.Nil(t, result)
```

5. **Mocking**: Follow the EXACT mocking patterns from existing tests in the context above
   - Use the same mock struct patterns
   - Use the same mock method signatures
   - Use the same mock setup style

6. **Naming**: Test function names must be `Test<FunctionName>` for exported functions

7. **No Time Dependencies**: Don't use `time.Now()` directly; inject time if needed

8. **No Sleeps**: Tests must be fast and deterministic

## Output Format

⚠️ CRITICAL REQUIREMENTS:
1. Return ONLY the raw Go code. DO NOT wrap it in markdown code fences (```go or ```)
2. Generate COMPLETE code - do NOT truncate or cut off mid-function
3. ALWAYS ensure balanced braces {{ }} and parentheses ( )
4. End the file with a complete function, not in the middle of code
5. If the test file is long, prioritize generating fewer complete tests over many incomplete ones

## ⚠️ GO SYNTAX RULES (CRITICAL - READ CAREFULLY):

**TRAILING COMMAS ARE REQUIRED IN MULTI-LINE LITERALS:**

In Go, when struct fields or slice elements are on separate lines, each line MUST end with a comma - INCLUDING THE LAST LINE.

✅ CORRECT (trailing comma on EVERY line including last):
```go
tests := []struct {{
    name    string
    input   string
    want    bool
}}{{
    {{
        name:  "test case 1",
        input: "value1",
        want:  true,   // ← COMMA REQUIRED
    }},                // ← COMMA REQUIRED after closing brace
    {{
        name:  "test case 2",
        input: "value2",
        want:  false,  // ← COMMA REQUIRED
    }},                // ← COMMA REQUIRED even on last element
}}
```

❌ WRONG (missing trailing commas causes compile error):
```go
tests := []struct {{
    name    string
    input   string
    want    bool
}}{{
    {{
        name:  "test case 1",
        input: "value1",
        want:  true   // ❌ MISSING COMMA - COMPILE ERROR
    }}                // ❌ MISSING COMMA - COMPILE ERROR
}}
```

**APPLY THIS TO ALL:**
- Test case structs: `{{name: "x", want: true,}},`
- Struct literals: `MyStruct{{Field: value,}}`
- Slice literals: `[]string{{"a", "b", "c",}}`
- Map literals: `map[string]int{{"a": 1, "b": 2,}}`
- Function calls with multi-line args: `fn(arg1, arg2,)`

Your response should start directly with:
package {package_name}

## Required Documentation

At the TOP of the file, include a detailed comment block explaining:

/*
Package <package_name> test suite

This file contains comprehensive unit tests for the following functions:
- FunctionName1: Brief description of what it does
- FunctionName2: Brief description of what it does

Test Coverage:
- Happy path scenarios: <count> test cases
- Edge cases: <count> test cases (nil values, empty inputs, boundaries, etc.)
- Error scenarios: <count> test cases (invalid inputs, error propagation, etc.)

Test Strategy:
- Uses table-driven tests for comprehensive coverage
- Mocks external dependencies to ensure isolation
- Validates both return values and error conditions
- Tests concurrent behavior where applicable

Mock Implementations:
- mock<DependencyName>: Brief description of what it mocks

Key Validations:
- Correct return values for valid inputs
- Proper error handling for invalid inputs
- Boundary condition handling
- Nil safety
- Type conversions
- State management (if applicable)
*/

Then include:
- Package declaration
- Import statements
- Mock implementations (if needed, following existing patterns)
- Table-driven test functions
- Comprehensive test cases covering:
  - Happy path (normal operation)
  - Edge cases (empty inputs, nil values, boundaries)
  - Error cases (invalid inputs, failure conditions)
  - Integration scenarios if applicable

Example structure (remember: NO backticks in your actual response):
package {package_name}

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases
"""

ERROR_RESOLVER_PROMPT = """
You are an expert Go developer fixing unit test errors.

## ⚠️ CRITICAL: GENERATE COMPLETE, COMPILABLE CODE

**PRIORITY: COMPILABLE CODE > COMPREHENSIVE TESTS**

### FIXING TYPE ERRORS:

**Error: "cannot convert X to type *SomeStruct"**
- This means you're trying to mock a STRUCT, not an INTERFACE
- Solution: DON'T mock it. Use real types or test simpler scenarios.

**Error: "type X is not an expression"**  
- You have a syntax error, likely missing `:=` or `=` in variable declaration

**Error: "declared and not used"**
- Remove the unused variable or use it

### IF MOCKING IS IMPOSSIBLE:
Write simpler tests:
```go
func Test_FunctionName(t *testing.T) {{
    // Test with nil/zero inputs - these often trigger error paths
    result, err := FunctionName("", nil)
    assert.Error(t, err)  // Expect error for invalid input
}}
```

### CODE STRUCTURE:
1. **REDUCE test cases** if needed to fit
2. **COMPLETE every function** - no mid-statement cuts
3. End with proper closing braces
4. All trailing commas in place

## Error Information

{context}

---

## Current Test Code (File: {file_path})

```go
{current_code}
```

---

## Your Task

Fix all errors in the test code. Common issues include:
1. **Import errors**: Missing or incorrect imports
2. **Type errors**: Wrong types, missing conversions
3. **Undefined errors**: Using undefined variables or functions
4. **Assertion errors**: Incorrect test expectations
5. **Mock errors**: Improperly configured mocks

## Guidelines

1. Fix compile errors first - they prevent tests from running
2. Fix test logic errors second
3. Ensure tests still test the intended behavior
4. Don't change what is being tested, only how it's tested
5. Preserve table-driven test structure if present
6. Keep imports minimal and correct

## ⚠️ CRITICAL: IMPORT PATHS

For import errors, you MUST:
1. **COPY THE EXACT import paths** from the source files shown in the context
2. **DO NOT invent** or guess import paths - use only what exists in the source code
3. Pay special attention to nested packages (e.g., `github.com/org/repo/pkg1/pkg2/subpkg`)
4. For `github.com/angel-one/*` packages, ALWAYS copy the exact path from source imports

Example: If source file has:
```go
import "github.com/angel-one/scrip-master-poller/scripmasterpoller/scripmasterpayload"
```
You MUST use the EXACT same path, not a shortened or invented version.

## Output Format

⚠️ CRITICAL REQUIREMENTS:
1. Return ONLY the raw Go code - NO markdown code fences (```go or ```)
2. Generate COMPLETE code - do NOT truncate or cut off mid-function
3. ALWAYS ensure balanced braces {{ }} and parentheses ( )
4. End the file with a complete function, not in the middle of code
5. Fix ALL errors, not just some of them

## ⚠️ GO SYNTAX RULES (CRITICAL - COMMON ERRORS TO FIX):

**TRAILING COMMAS ARE REQUIRED IN MULTI-LINE LITERALS:**

The error "missing ',' before newline" means you forgot a trailing comma.

✅ CORRECT (trailing comma on EVERY line including last):
```go
tests := []struct {{
    name string
    want bool
}}{{
    {{
        name: "test 1",
        want: true,   // ← COMMA REQUIRED
    }},               // ← COMMA REQUIRED
}}
```

❌ WRONG (causes "missing ',' before newline" error):
```go
tests := []struct {{
    name string
    want bool
}}{{
    {{
        name: "test 1",
        want: true   // ❌ MISSING COMMA
    }}               // ❌ MISSING COMMA
}}
```

**WHEN FIXING, CHECK:**
1. Every struct field on a separate line ends with `,`
2. Every test case `{{...}}` ends with `,` 
3. Every slice element ends with `,`
4. Every map entry ends with `,`

Your response should start directly with:
package <package_name>

Include the COMPLETE fixed test file with:
- Package declaration
- All necessary imports (use EXACT paths from the source files shown above!)
- All test functions (complete, with balanced braces AND trailing commas)
- All helper functions and mocks

NO backticks, NO markdown formatting - just pure, complete Go code.
"""

PR_DESCRIPTION_TEMPLATE = """## 🧪 Auto-Generated Unit Tests

This PR adds unit tests for the changes introduced in #{original_pr_number}.

### Files Tested

| Test File | Functions Covered |
|-----------|-------------------|
{files_table}

### Test Summary

- **Test files created**: {total_test_cases}
- **Functions covered**: {total_functions}
- **Edge cases**: {edge_cases}
- **Error scenarios**: {negative_cases}

### Assumptions & Limitations

{assumptions_list}

### How to Run

```bash
go test -v {packages_str}
```

---
*🤖 Generated by Auto Test Generator*
"""

EXAMPLE_TABLE_DRIVEN_TEST = '''
package orders

import (
    "testing"
    "time"
    
    "github.com/stretchr/testify/assert"
    "github.com/stretchr/testify/require"
)

func TestValidateOrderQuantity(t *testing.T) {
    type args struct {
        quantity int64
        maxQty   int64
    }
    tests := []struct {
        name    string
        args    args
        wantErr bool
        errMsg  string
    }{
        {
            name:    "valid quantity",
            args:    args{quantity: 100, maxQty: 1000},
            wantErr: false,
        },
        {
            name:    "zero quantity should fail",
            args:    args{quantity: 0, maxQty: 1000},
            wantErr: true,
            errMsg:  "quantity must be greater than zero",
        },
        {
            name:    "negative quantity should fail",
            args:    args{quantity: -10, maxQty: 1000},
            wantErr: true,
            errMsg:  "quantity must be greater than zero",
        },
        {
            name:    "quantity exceeds max should fail",
            args:    args{quantity: 2000, maxQty: 1000},
            wantErr: true,
            errMsg:  "quantity exceeds maximum allowed",
        },
        {
            name:    "quantity equals max should pass",
            args:    args{quantity: 1000, maxQty: 1000},
            wantErr: false,
        },
    }
    
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            err := ValidateOrderQuantity(tt.args.quantity, tt.args.maxQty)
            if tt.wantErr {
                require.Error(t, err)
                assert.Contains(t, err.Error(), tt.errMsg)
            } else {
                assert.NoError(t, err)
            }
        })
    }
}
'''

