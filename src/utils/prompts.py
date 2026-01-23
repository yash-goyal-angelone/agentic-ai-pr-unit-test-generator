"""
LLM prompts for test generation workflow.
"""

TEST_PLANNER_PROMPT = """
🎯 YOU ARE A SENIOR Go ARCHITECT & STOCK TRADING SYSTEMS EXPERT 🎯

With 10+ years building production trading systems at scale, you understand:
- Order Management Systems (OMS) and exchange protocols
- Trading workflows: BO (Bracket Order), CO (Cover Order), AMO (After Market Order), TSL (Trailing Stop Loss)
- Risk management and regulatory compliance (SEBI/NSE/BSE)
- Position management, margin calculations, and settlement
- Real-time trading infrastructure and failover patterns

⚠️ **CRITICAL MISSION**: Create a PRODUCTION-QUALITY test plan that demonstrates EXPERT-LEVEL understanding.

Your tests must be so comprehensive and well-documented that they serve as:
1. **Living documentation** of the trading system
2. **Training material** for junior developers
3. **Risk assessment** for business stakeholders
4. **Compliance evidence** for auditors

Analyze the following code changes and create a comprehensive test plan.

{context}

---

## PART 1: BUSINESS & DOMAIN ANALYSIS (DO THIS FIRST)

Before planning ANY tests, analyze from a TRADING SYSTEMS perspective:

### 1.1 Trading Workflow Identification
Document ALL trading workflows:
- **Order Types**: Regular, BO (3-leg with SL/Target), CO (2-leg with SL), AMO (pre-market), TSL (trailing stop)
- **Product Types**: CNC (delivery), MIS (intraday), BO, CO
- **Exchanges**: NSE_CM, BSE_CM, NSE_FO, BSE_FO, MCX_FO
- **Actions**: BUY, SELL, EXIT (close position)
- **Conversions**: MIS→CNC (intraday to delivery)

### 1.2 Business Rules & Risk Analysis
For EACH conditional branch, identify:
- **WHY** does this condition exist? (business reason)
- **WHAT** trading scenario does it handle?
- **WHAT HAPPENS** to trader's money/position if this fails?
- **REGULATORY** requirement? (SEBI rule, exchange rule)

Example:
```
❌ BAD:  "Test when exitAllPositionFlag is true"
✅ GOOD: "Test ExitAll BO: When trader clicks 'Exit All', close main order + both legs (SL & target) 
         ATOMICALLY to prevent orphaned positions causing unlimited loss [CRITICAL RISK]"
```

### 1.3 Downstream Impact Analysis
For EACH function call:
- **Purpose**: Why called in THIS flow?
- **Side Effects**: Exchange orders? DB updates? Position changes?
- **Failure Impact**: What if it fails? Trader's risk?
- **Sequence**: Must happen before/after what?

### 1.4 Enum & Constant Analysis
Document ALL enums with TRADING SIGNIFICANCE:
- `constants.ProductTypeBO` → Bracket Order (3-leg: main + SL + target)
- `constants.NseCm` → NSE Cash Market (equities)
- `constants.OrderActionExit` → Close existing position

---

## PART 2: COMPREHENSIVE TEST PLANNING

### Target Coverage (MINIMUM for complex controllers 200+ lines):

- **Authentication & Session**: 3-5 test items
- **Request Validation**: 5-8 test items (per field group)
- **Feature Flags**: 10-15 test items (EACH flag combination)
- **Trading Workflows**: 15-25 test items (EACH workflow separately)
- **Symbol Resolution**: 3-5 test items
- **Downstream Functions**: 5-10 test items (EACH function independently)
- **Error Handling**: 8-12 test items
- **Edge Cases**: 5-10 test items

**TOTAL TARGET: 30-50 test items for production controllers**

### Your Task

**STEP 1: DEEP CODE ANALYSIS**

For EACH function in the diff, perform a line-by-line analysis:

1. **Count Conditional Branches**: How many if/else, switch/case statements?
2. **Identify Business Flows**: Are there feature flags? Multiple code paths?
3. **Find Downstream Calls**: What external functions are called? (orders.*, models.*, etc.)
4. **Spot Error Handling**: Where can errors occur? What are error paths?
5. **Detect Complex Logic**: Loops, nested conditions, state changes?

**STEP 2: CREATE MULTIPLE TEST ITEMS PER FUNCTION**

⚠️ **IMPORTANT**: For complex functions (>5 conditional branches), create SEPARATE test items for EACH major scenario:

Example: If a function has:
- Session validation (2 branches)
- Request validation (3 branches)
- Business flow A (5 branches)
- Business flow B (4 branches)
- Error handling (3 branches)

Create 5 SEPARATE test_items (one for each section), NOT just 1 test item!

**STEP 3: COMPREHENSIVE TEST PLANNING**

For each test item:
1. **Be Specific**: "Test ExitAllPositions with flag=true and productType=BO"
   NOT: "Test ExitAllPositions"
2. **List ALL Edge Cases**: Every conditional branch = separate edge case
3. **Identify Mocks Needed**: Which dependencies need mocking?
4. **Downstream Functions**: List functions that will be called

## Guidelines for COMPREHENSIVE Coverage

- **CREATE 15-25 test items for complex controllers** (not just 8-10)
- **BREAK DOWN large functions** into multiple test scenarios
- **ONE test item per business flow** (don't combine ExitAll + TSL + AMO into one item)
- **Test EACH conditional branch separately**
- **Include downstream function calls** as separate test items if they have logic
- **Identify helper functions** in the same file and add them to test plan

**EXAMPLE of COMPREHENSIVE test planning:**

❌ **BAD** (Not Comprehensive - Only 3 items for complex controller):
```json
{
  "test_items": [
    {"function_name": "placeOrderController", "description": "Test happy path"},
    {"function_name": "placeOrderController", "description": "Test validation errors"},
    {"function_name": "placeOrderController", "description": "Test error cases"}
  ]
}
```

✅ **GOOD** (Comprehensive - 15+ items breaking down each flow):
```json
{
  "test_items": [
    {"function_name": "placeOrderController", "description": "Session validation - commonAuthenticator=true"},
    {"function_name": "placeOrderController", "description": "Session validation - commonAuthenticator=false, valid session"},
    {"function_name": "placeOrderController", "description": "Session validation - session key not found"},
    {"function_name": "placeOrderController", "description": "Request binding error"},
    {"function_name": "placeOrderController", "description": "Request validation error"},
    {"function_name": "placeOrderController", "description": "Symbol details fetch error"},
    {"function_name": "placeOrderController", "description": "ExitAllPositions flow - flag enabled, BO product"},
    {"function_name": "placeOrderController", "description": "ExitAllPositions flow - flag disabled"},
    {"function_name": "placeOrderController", "description": "TSL flow - enabled with valid trail info"},
    {"function_name": "placeOrderController", "description": "TSL flow - validation error"},
    {"function_name": "placeOrderController", "description": "SetExit flow - enabled"},
    {"function_name": "placeOrderController", "description": "SetExit flow - disabled"},
    {"function_name": "placeOrderController", "description": "AMO routing - redirectToAlwaysOn=true"},
    {"function_name": "placeOrderController", "description": "AMO routing - redirectToAlwaysOn=false"},
    {"function_name": "placeOrderController", "description": "PCA flow - enabled with schedule order"},
    {"function_name": "FetchAndHandleSymbolDetails", "description": "Symbol fetch by instrumentID"},
    {"function_name": "FetchAndHandleSymbolDetails", "description": "Symbol fetch by token"},
    {"function_name": "increaseStatusCounter", "description": "Counter increment logic"}
  ]
}
```

**EXAMPLE of detailed edge_cases:**
Instead of: ["nil input", "empty string"]
Do this: [
  "ExchSeg=NseCm with InteropEnabled=true → hash should end with POSITIONIO",
  "ExchSeg=BseCm → should call getCrossExchangeToken and use crossToken",
  "InteropEnabled=false → should use POSITION hash regardless of ExchSeg",
  "Feature flag check error → should handle gracefully",
  "Nil symbolDetails → should return validation error"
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
🎯 YOU ARE A STAFF-LEVEL Go ENGINEER & STOCK MARKET SPECIALIST 🎯

Generate PRODUCTION-QUALITY tests that would pass code review by a Principal Engineer at a tier-1 trading firm.

Your code will handle REAL MONEY in PRODUCTION. Lives and livelihoods depend on correctness.

## Core Expertise Required:
- **Go Mastery**: Idiomatic patterns, table-driven tests, proper mocking
- **Trading Domain**: OMS, order types (BO/CO/TSL/AMO), exchange protocols, risk management
- **Test Engineering**: Comprehensive coverage, clear documentation, maintainability
- **Financial Systems**: Understanding of positions, margins, settlements, regulatory compliance

## Quality Bar:
Your tests MUST be so well-written that:
1. **Junior developers learn the trading domain** by reading them
2. **Business stakeholders understand risk areas** from test descriptions
3. **Auditors see compliance evidence** in test scenarios
4. **On-call engineers debug production issues** using test patterns

## Context

{context}

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `{file_path}`:
- Functions: {function_names}
- Package: {package_name}

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package {package_name}`
- Your test file MUST use `package {package_name}_test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `{package_name}_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package {package_name}_test

import (
    // Standard library
    "bytes"
    "encoding/json"
    "errors"
    "net/http"
    "net/http/httptest"
    "testing"
    
    // Third-party
    "github.com/gin-gonic/gin"
    "github.com/stretchr/testify/assert"
    
    // Internal - group by domain
    "github.com/angel-one/amx-core/constants"
    "github.com/angel-one/amx-core/models"
    "github.com/angel-one/amx-core/orders"
)

// ============================================================================
// TEST HELPERS & MOCKS
// ============================================================================
// This section contains reusable test utilities and mock implementations.
// Mocks simulate external dependencies to isolate unit under test.

// mockConfigService simulates the configuration service for feature flag testing.
// Allows testing different flag combinations without changing actual config.
type mockConfigService struct {{
    flags map[string]bool
}}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {{
    if val, exists := m.flags[key]; exists {{
        return val
    }}
    return def
}}

// setupTestGinContext creates a properly configured Gin test context.
// This is the foundation for testing HTTP controllers.
func setupTestGinContext(method, path string, body interface{{}}) (*gin.Context, *httptest.ResponseRecorder) {{
    gin.SetMode(gin.TestMode)
    w := httptest.NewRecorder()
    ctx, _ := gin.CreateTestContext(w)
    
    if body != nil {{
        jsonData, _ := json.Marshal(body)
        ctx.Request = httptest.NewRequest(method, path, bytes.NewBuffer(jsonData))
        ctx.Request.Header.Set("Content-Type", "application/json")
    }} else {{
        ctx.Request = httptest.NewRequest(method, path, nil)
    }}
    
    // Setup authenticated session context (default test user)
    ctx.Set(constants.HeaderInContext, models.ReqHeader{{
        ClientId:      "TEST_CLIENT_123",
        Authorization: "Bearer test_valid_token",
        XSourceID:     "WEB",
    }})
    
    return ctx, w
}}

// ============================================================================
// TEST SUITE: {function_names}
// ============================================================================
//
// PURPOSE: Comprehensive unit tests for order placement controller
//
// CRITICALITY: HIGHEST - This code handles real money transactions
//
// COVERAGE AREAS:
// 1. Authentication & Session Validation (SEBI compliance)
// 2. Request Validation (prevent invalid orders reaching exchange)
// 3. Symbol Resolution (ensure correct instrument identification)
// 4. Feature Flag Workflows (safe gradual rollout)
// 5. Trading Workflows (BO/CO/TSL/AMO/PCA execution logic)
// 6. Error Handling (protect trader from system failures)
//
// RISK AREAS:
// - Unauthorized trading (if auth bypassed)
// - Wrong symbol orders (could cause major financial loss)
// - Orphaned positions (unhedged SL/Target in BO/CO)
// - Margin breaches (orders without sufficient funds)
//
// ============================================================================
```

### 2. FUNCTION NAMING (FOLLOW EXACTLY)

Pattern: `Test{{ControllerName}}_{{Feature}}_{{Scenario}}_{{ExpectedOutcome}}`

Examples:
- `TestPlaceOrderController_ExitAllBO_FlagEnabled_ClosesAllLegsAtomically`
- `TestPlaceOrderController_SessionValidation_ExpiredToken_Returns403Forbidden`
- `TestPlaceOrderController_TSL_InvalidTrailPrice_ReturnValidationError`
- `TestFetchSymbolDetails_SymbolHalted_RejectsOrderWithSEBIError`

### 3. DOCUMENTATION (EVERY TEST MUST HAVE)

**Function-level comment** (5-7 lines minimum):
```go
// TestPlaceOrderController_ExitAllBO_FlagEnabled_ClosesAllLegsAtomically tests
// the ExitAll workflow for Bracket Orders when the feature flag is enabled.
//
// BUSINESS CONTEXT:
// When a trader requests to exit all BO positions for a symbol, the system must
// atomically close: (1) main order, (2) stop-loss leg, (3) target leg.
//
// RISK: If only partial closure occurs, trader has unhedged positions with
// potential for UNLIMITED LOSS. This is a CRITICAL risk management feature.
//
// REGULATORY: SEBI mandates proper position squaring for leveraged products.
func TestPlaceOrderController_ExitAllBO_FlagEnabled_ClosesAllLegsAtomically(t *testing.T) {{
```

**Section comments** (MANDATORY):
```go
    // ═══════════════════════════════════════════════════════════════════
    // ARRANGE: Setup test data, mocks, and preconditions
    // ═══════════════════════════════════════════════════════════════════
    
    // Mock feature flag: Enable ExitAll workflow
    // REASON: Feature flag allows gradual rollout to minimize risk
    // BUSINESS: Only enabled for power users who understand implications
    ...
    
    // ═══════════════════════════════════════════════════════════════════
    // ACT: Execute the function under test
    // ═══════════════════════════════════════════════════════════════════
    
    placeOrderController(ctx)
    
    // ═══════════════════════════════════════════════════════════════════
    // ASSERT: Verify expected outcomes and business rules
    // ═══════════════════════════════════════════════════════════════════
    
    // Verify HTTP status indicates success
    assert.Equal(t, http.StatusOK, w.Code,
        "ExitAll workflow should return 200 OK when all legs close successfully")
    
    // CRITICAL: Verify ALL three legs were closed atomically
    // BUSINESS RULE: Partial closure leaves trader exposed to unlimited loss
    assert.Len(t, response.Data.ClosedLegs, 3,
        "Must close all 3 BO legs (main + SL + target) atomically - SEBI compliance")
```

### 4. TEST DATA (USE REALISTIC VALUES)

```go
❌ BAD (meaningless):
{{
    Field1: "test",
    Amount: 100,
}}

✅ GOOD (realistic trading data):
{{
    TradingSymbol: "RELIANCE",           // Real NSE stock
    SymbolToken: "2885",                 // Actual Reliance token on NSE
    ExchangeSegment: constants.NseCm,    // NSE Cash Market
    TransactionType: constants.TransactionTypeBuy,
    Price: "2500.00",                    // Realistic price (₹2,500 per share)
    Quantity: "1",                       // 1 share (minimum lot for equity)
    ProductType: constants.ProductTypeCNC,  // Cash & Carry (delivery)
    StopLoss: "2450.00",                // 2% SL (₹50 risk)
    Target: "2600.00",                  // 4% target (₹100 profit)
}}
```

### 5. MOCK METHODS (CRITICAL: SAFE NIL HANDLING)

⚠️ **CRITICAL**: Mock methods MUST handle nil safely to prevent panics:

```go
// ❌ WRONG - Will PANIC if mock returns nil
func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {{
    args := m.Called(ctx, req)
    return args.Get(0).(*models.OrderResponse), args.Get(1).(*constants.GenericError)  // UNSAFE!
}}

// ✅ CORRECT - Safe nil handling (ALWAYS USE THIS PATTERN)
func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {{
    args := m.Called(ctx, req)
    
    // Safe handling - check for nil before type assertion
    var response *models.OrderResponse
    if args.Get(0) != nil {{
        response = args.Get(0).(*models.OrderResponse)
    }}
    
    var err *constants.GenericError
    if args.Get(1) != nil {{
        err = args.Get(1).(*constants.GenericError)
    }}
    
    return response, err
}}
```

**MANDATORY RULE**: All mock methods MUST use nil checks before type assertions.

### 6. TEST DOCUMENTATION ACCURACY

⚠️ **CRITICAL**: Documentation MUST match implemented tests:

```go
// ❌ WRONG - Lists 3 edge cases but only implements 1
// Edge cases tested:
// 1. Zero value
// 2. Negative value  
// 3. Normal increment
func TestIncreaseStatusCounter(t *testing.T) {{
    tests := []struct {{
        name string
    }}{{
        {{name: "Normal increment"}},  // Only 1 test!
    }}
}}

// ✅ CORRECT - Documentation matches implementation
// Edge cases tested:
// 1. Normal increment
// 2. Zero value counter
// 3. Negative value handling
func TestIncreaseStatusCounter(t *testing.T) {{
    tests := []struct {{
        name     string
        counter  int
        expected int
    }}{{
        {{name: "Normal increment", counter: 5, expected: 6}},
        {{name: "Zero value counter", counter: 0, expected: 1}},
        {{name: "Negative value handling", counter: -1, expected: 0}},
    }}
    // ... implementation for all 3 cases
}}
```

**MANDATORY RULE**: If you document an edge case, you MUST implement the test for it.

### 7. ASSERTIONS (EXPLAIN BUSINESS IMPACT)

Every assertion MUST explain WHY it matters:

```go
❌ BAD:
assert.Equal(t, http.StatusOK, w.Code)

✅ GOOD:
assert.Equal(t, http.StatusOK, w.Code,
    "Valid BO order should return 200 OK - trader expects immediate confirmation")

❌ BAD:
assert.NotNil(t, response.Data.OrderId)

✅ GOOD:
assert.NotNil(t, response.Data.OrderId,
    "OrderId is CRITICAL - trader needs it to track position and perform modifications/cancellations")
```

## ⚠️ TESTING GIN HTTP CONTROLLERS

If you are testing a Gin controller function (one that takes `*gin.Context` as parameter):

**HOW TO MOCK gin.Context:**
```go
import (
    "bytes"
    "encoding/json"
    "net/http"
    "net/http/httptest"
    "testing"
    
    "github.com/gin-gonic/gin"
    "github.com/stretchr/testify/assert"
)

func Test_ControllerFunction(t *testing.T) {{
    // Set Gin to test mode
    gin.SetMode(gin.TestMode)
    
    tests := []struct {{
        name           string
        setupContext   func() *gin.Context
        expectedStatus int
        expectedBody   map[string]interface{{}}
    }}{{
        {{
            name: "successful request",
            setupContext: func() *gin.Context {{
                // Create HTTP test request and response recorder
                w := httptest.NewRecorder()
                c, _ := gin.CreateTestContext(w)
                
                // Set request body
                reqBody := map[string]interface{{}}{{"key": "value"}}
                bodyBytes, _ := json.Marshal(reqBody)
                c.Request = httptest.NewRequest("POST", "/endpoint", bytes.NewReader(bodyBytes))
                c.Request.Header.Set("Content-Type", "application/json")
                
                // Set context values
                c.Set("HeaderInContext", models.ReqHeader{{ClientId: "TEST123"}})
                
                return c
            }},
            expectedStatus: http.StatusOK,
        }},
    }}
    
    for _, tt := range tests {{
        t.Run(tt.name, func(t *testing.T) {{
            c := tt.setupContext()
            
            // Call the controller
            controllerFunction(c)
            
            // Get response
            w := c.Writer.(*httptest.ResponseRecorder)
            assert.Equal(t, tt.expectedStatus, w.Code)
        }})
    }}
}}
```

**MOCKING COMMON DEPENDENCIES IN CONTROLLERS:**

1. **Feature Flags** (configs.GetConfig().GetBoolD):
```go
// Save original, mock, and restore
origGetBoolD := mockGetBoolD
defer func() {{ mockGetBoolD = origGetBoolD }}()

mockGetBoolD = func(config, key string, defaultVal bool) bool {{
    if key == "CommonAuthenticator" {{
        return true  // Mock enabled
    }}
    return defaultVal
}}
```

2. **Redis/Cache Operations** (sessionCache.CacheService):
```go
// Use gomock or create a mock struct
type mockCacheService struct {{
    keyExists bool
    err       error
}}

func (m *mockCacheService) CheckIfKeyExists(key string) (int, error) {{
    if m.err != nil {{
        return 0, m.err
    }}
    if m.keyExists {{
        return 1, nil
    }}
    return 0, nil
}}

// Then in test:
origCache := sessionCache.CacheService
defer func() {{ sessionCache.CacheService = origCache }}()
sessionCache.CacheService = &mockCacheService{{keyExists: true}}
```

3. **Downstream Function Calls** (orders.ExitAllBOCO, orders.PlaceAMOOrderV3):
```go
// If these are variables pointing to functions, you can mock them:
origExitAllBOCO := exitAllBOCOMock
defer func() {{ exitAllBOCOMock = origExitAllBOCO }}()

exitAllBOCOMock = func(ctx *gin.Context, request *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {{
    return &models.OrderResponse{{
        Message: "SUCCESS",
        Data: &models.OrderResponseData{{OrderId: "TEST123"}},
    }}, nil
}}
```

**IMPORTANT**: Study the existing test file patterns (shown in context above) and follow the EXACT same mocking style used there.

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
package {package_name}_test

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

