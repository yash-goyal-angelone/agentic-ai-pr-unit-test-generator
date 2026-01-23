"""
ENHANCED LLM prompts for SENIOR-LEVEL test generation with stock market domain expertise.
"""

TEST_PLANNER_PROMPT_ENHANCED = """
You are a SENIOR Go developer with 10+ years of experience in stock trading systems and a deep understanding of:
- Order Management Systems (OMS)
- Trading workflows (BO/CO/AMO/TSL/PCA)
- Exchange protocols (NSE, BSE)
- Position management and margin calculations
- Real-time trading infrastructure

Your task is to plan COMPREHENSIVE, PRODUCTION-QUALITY unit tests that demonstrate EXPERT-LEVEL understanding.

{context}

---

## PART 1: STOCK MARKET DOMAIN ANALYSIS

Before planning ANY tests, analyze the code from a TRADING SYSTEMS perspective:

### 1.1 Trading Workflow Identification
Identify and document ALL trading workflows in the code:
- **Order Types**: Regular, BO (Bracket Order), CO (Cover Order), AMO (After Market Order), TSL (Trailing Stop Loss)
- **Product Types**: CNC, MIS, INTRADAY, BO, CO
- **Exchange Segments**: NSE_CM, BSE_CM, NSE_FO, BSE_FO, MCX, etc.
- **Order Actions**: BUY, SELL, EXIT
- **Position Conversions**: MIS to CNC, INTRADAY to DELIVERY

### 1.2 Business Rules Deep Dive
For EACH conditional branch, identify the BUSINESS REASON:
- WHY does this condition exist?
- WHAT trading scenario does it handle?
- WHAT is the REGULATORY or RISK requirement behind it?
- WHAT happens to the trader's position/money if this path executes?

Example:
```
❌ BAD: "Test when exitAllPositionFlag is true"
✅ GOOD: "Test ExitAll BO positions - When trader requests exit of all Bracket Orders, 
         system should close main order AND exit legs (stop-loss and target), 
         ensuring no orphaned positions remain that could cause unlimited loss"
```

### 1.3 Enum and Constant Analysis
Document ALL enums, constants, and their TRADING SIGNIFICANCE:
- `constants.NseCm` → National Stock Exchange Cash Market
- `constants.ProductTypeBO` → Bracket Order (3-leg order with SL and target)
- `constants.OrderActionExit` → Close existing position
- `constants.HeaderInContext` → Request header containing client auth/session data

For EACH enum used in conditionals, create test scenarios.

### 1.4 Downstream Function Impact Analysis
For EACH downstream function call, analyze:
- **Purpose**: Why is this function called in THIS workflow?
- **Side Effects**: Does it modify positions, send exchange orders, update DB?
- **Failure Impact**: What happens to trader if this function fails?
- **Sequence**: Must it happen before/after other operations?

Example:
```go
orders.ExitAllBOCO(ctx, &mapReq)
// PURPOSE: Closes all Bracket/Cover order legs for the symbol
// SIDE EFFECTS: Sends multiple order cancellation requests to exchange
// FAILURE IMPACT: Trader may have unhedged positions (CRITICAL RISK)
// SEQUENCE: Must be called BEFORE regular order placement to avoid duplicate positions
```

---

## PART 2: COMPREHENSIVE TEST PLANNING

### 2.1 Test Coverage Requirements (MANDATORY)

For a PRODUCTION-QUALITY test suite, you MUST create:

**MINIMUM test items for complex controllers (200+ lines):**
- Authentication/Session validation: 3-5 test items
- Request validation (per field group): 2-3 test items each
- EACH feature flag combination: 1 test item per combination
- EACH trading workflow: 3-5 test items (happy + error paths)
- EACH downstream function: 1-2 test items
- Helper functions: 1-2 test items each
- Edge cases and boundary conditions: 5-10 test items

**TOTAL: Aim for 25-40 test items for complex controllers**

### 2.2 Test Item Structure (FOLLOW THIS FORMAT)

Each test item MUST include:

```json
{
  "function_name": "placeOrderController",
  "test_type": "unit",
  "description": "ExitAll BO positions - flag enabled, valid BO product, successful exchange response",
  "business_context": "When trader clicks 'Exit All' for Bracket Orders, system must close main order and both legs (SL & target) atomically to prevent orphaned positions that could cause unlimited loss",
  "priority": 1,
  "test_scenarios": [
    "Setup: exitAllPositionFlag=true, productType=BO, valid market protection config",
    "Mock: orders.ExitAllBOCO returns success with orderIds",
    "Expect: HTTP 200, response contains all closed orderIds, no further order placement"
  ],
  "edge_cases": [
    "ExitAllBOCO returns partial failure - some legs closed, some failed",
    "ExitAllBOCO times out - verify retry logic",
    "Market is closed - verify rejection with proper error code"
  ],
  "mocks_required": [
    "configs.GetConfig().GetBoolD for exitAllPositionFlag",
    "orders.ExitAllBOCO",
    "sessionCache.CacheService for session validation"
  ],
  "downstream_functions": ["orders.ExitAllBOCO", "models.PlaceOrderMapperV5"],
  "enums_tested": ["constants.ProductTypeBO", "constants.OrderActionExit"],
  "risk_level": "CRITICAL - Unhedged positions can cause unlimited loss"
}
```

### 2.3 Mandatory Test Categories

**Category 1: Authentication & Authorization** (3-5 items)
- Common authenticator enabled/disabled
- Valid session key in Redis
- Expired session key
- Missing session key
- Invalid token format

**Category 2: Request Validation** (5-8 items)
- JSON binding errors
- Missing mandatory fields
- Invalid enum values
- Out-of-range numeric fields
- Invalid symbol/token combinations

**Category 3: Feature Flag Workflows** (10-15 items for each major flag)
For `exitAllPositionFlag`:
- Flag enabled + BO product → Success path
- Flag enabled + CO product → Success path
- Flag enabled + validation error → Proper rejection
- Flag enabled + ExitAllBOCO failure → Error handling
- Flag disabled + BO product → Normal order placement

**Category 4: Trading Workflows** (15-25 items)
- Regular order (CNC/MIS)
- BO order with TSL
- CO order
- AMO order with redirect logic
- Position conversion scenarios
- Exit orders

**Category 5: Symbol & Market Data** (3-5 items)
- FetchSymbolDetails by instrument ID
- FetchSymbolDetails by token
- Symbol not found scenarios
- Invalid exchange segment

**Category 6: Downstream Functions** (5-10 items)
Test EACH major downstream function independently

**Category 7: Error Handling & Edge Cases** (8-12 items)
- Network timeouts
- Exchange rejections
- Margin insufficient
- Symbol halted/banned
- Market closed

---

## PART 3: CODE QUALITY REQUIREMENTS

### 3.1 Test Function Naming Convention
Use crystal-clear names that describe the BUSINESS SCENARIO:

```go
❌ BAD:
func TestPlaceOrder1(t *testing.T)
func TestPlaceOrder_Error(t *testing.T)

✅ GOOD:
func TestPlaceOrderController_ExitAllBO_Success_ClosesAllLegsAtomically(t *testing.T)
func TestPlaceOrderController_AMORedirect_WhenAlwaysOnEnabled_RoutesToAMOService(t *testing.T)
func TestPlaceOrderController_SessionExpired_ReturnsHTTP403_WithInvalidTokenError(t *testing.T)
```

### 3.2 Comments & Documentation Requirements

**EVERY test function MUST have:**

1. **Function-level comment** (3-5 lines) explaining:
   - WHAT business scenario is being tested
   - WHY this scenario is important
   - WHAT the expected behavior is

2. **Section comments** within the test:
   - `// ARRANGE: Setup test data and mocks` 
   - `// ACT: Execute the controller`
   - `// ASSERT: Verify expected outcomes`

3. **Inline comments** for complex logic:
   - Mock setup: WHY are we mocking this value?
   - Assertions: WHAT business rule are we verifying?

Example:
```go
// TestPlaceOrderController_ExitAllBO_Success_ClosesAllLegsAtomically tests the ExitAll workflow
// for Bracket Orders. When a trader requests to exit all BO positions for a symbol, the system
// must atomically close:
// 1. The main order
// 2. The stop-loss leg
// 3. The target leg
// This prevents orphaned positions that could expose the trader to unlimited loss if only
// some legs are closed. This is a CRITICAL risk management feature.
func TestPlaceOrderController_ExitAllBO_Success_ClosesAllLegsAtomically(t *testing.T) {
    // ARRANGE: Setup test data and mocks
    
    // Mock feature flag to enable ExitAll workflow
    // BUSINESS REASON: Feature flag allows gradual rollout to minimize risk
    mockConfigGetBoolD = func(config, key string, def bool) bool {
        if key == constants.ExitAllPositionsFlag {
            return true // Simulate flag enabled for this client
        }
        return def
    }
    
    // Mock ExitAllBOCO to simulate successful exchange response
    // BUSINESS REASON: We're testing the controller logic, not the exchange adapter
    var capturedRequest *models.AMXPlaceOrderReq
    mockExitAllBOCO = func(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
        capturedRequest = req
        return &models.OrderResponse{
            Message: "SUCCESS",
            Data: &models.OrderResponseData{
                OrderId: "MAIN123",
                // Exchange confirms all three legs closed successfully
                ClosedLegs: []string{"MAIN123", "SL456", "TARGET789"},
            },
        }, nil
    }
    
    // Setup Gin context with BO exit request
    gin.SetMode(gin.TestMode)
    w := httptest.NewRecorder()
    ctx, _ := gin.CreateTestContext(w)
    
    requestBody := models.PlaceOrderReqV5{
        ProductType: constants.ProductTypeBO, // Bracket Order
        ExitAllPositions: true, // Trader wants to exit ALL BO positions
        InstrumentID: "RELIANCE-EQ",
        SymbolToken: "2885",
        ExchangeSegment: constants.NseCm,
    }
    jsonData, _ := json.Marshal(requestBody)
    ctx.Request = httptest.NewRequest("POST", "/v5/order", bytes.NewBuffer(jsonData))
    ctx.Request.Header.Set("Content-Type", "application/json")
    
    // Setup session context (simulating authenticated user)
    ctx.Set(constants.HeaderInContext, models.ReqHeader{
        ClientId: "TEST123",
        Authorization: "Bearer valid_token",
    })
    
    // ACT: Execute the controller function
    placeOrderController(ctx)
    
    // ASSERT: Verify expected outcomes
    
    // Verify HTTP response indicates success
    assert.Equal(t, http.StatusOK, w.Code, 
        "Expected HTTP 200 when ExitAll succeeds")
    
    // Verify ExitAllBOCO was called (not regular order placement)
    assert.NotNil(t, capturedRequest, 
        "ExitAllBOCO should be called when ExitAll flag is enabled")
    
    // Verify correct product type was passed to downstream function
    assert.Equal(t, constants.ProductTypeBO, capturedRequest.ProductType,
        "Product type must be preserved to ensure correct leg identification")
    
    // Verify response body contains all closed order IDs
    var response models.APIResV5
    json.Unmarshal(w.Body.Bytes(), &response)
    assert.Equal(t, "SUCCESS", response.Message)
    assert.Len(t, response.Data.ClosedLegs, 3,
        "All three BO legs (main, SL, target) must be closed atomically")
    
    // CRITICAL: Verify no further order placement occurred
    // BUSINESS REASON: ExitAll should ONLY close positions, not create new ones
    assert.False(t, regularOrderPlacementCalled,
        "Regular order placement must NOT be called during ExitAll workflow")
}
```

### 3.3 Table-Driven Test Structure

For functions with many scenarios, use table-driven tests with DESCRIPTIVE names:

```go
func TestFetchAndHandleSymbolDetails_AllScenarios(t *testing.T) {
    tests := []struct {
        name              string
        businessScenario  string // NEW: Explain the trading scenario
        instrumentID      string
        symbolToken       string
        exchangeSegment   string
        mockResponse      *scripmasterpayload.SymbolDetails
        mockError         error
        expectedStatus    int
        expectedErrorCode string
        riskLevel         string // NEW: Indicate risk level
    }{
        {
            name: "FetchByInstrumentID_Success_NSEEquity",
            businessScenario: "Trader enters symbol name (e.g., 'RELIANCE-EQ') - most common scenario",
            instrumentID: "RELIANCE-EQ",
            exchangeSegment: constants.NseCm,
            mockResponse: &scripmasterpayload.SymbolDetails{
                InstrumentID: "RELIANCE-EQ",
                Token: "2885",
                ExchangeSegment: constants.NseCm,
                LotSize: 1,
            },
            expectedStatus: 0, // Success path continues
            riskLevel: "LOW",
        },
        {
            name: "FetchByToken_Success_BSEEquity",
            businessScenario: "Algo trading system uses token for faster lookup",
            symbolToken: "500325",
            exchangeSegment: constants.BseCm,
            mockResponse: &scripmasterpayload.SymbolDetails{
                InstrumentID: "RELIANCE-EQ",
                Token: "500325",
                ExchangeSegment: constants.BseCm,
            },
            expectedStatus: 0,
            riskLevel: "LOW",
        },
        {
            name: "SymbolNotFound_ReturnsError_PreventsInvalidOrder",
            businessScenario: "Trader enters wrong symbol - system must reject to prevent order on wrong scrip",
            instrumentID: "INVALID-SYMBOL",
            mockError: errors.New("symbol not found in master"),
            expectedStatus: http.StatusBadRequest,
            expectedErrorCode: models.ErrInvalidSymbol.ErrorCode,
            riskLevel: "HIGH - Wrong symbol can cause large financial loss",
        },
        {
            name: "SymbolHalted_ReturnsError_ProtectsTrader",
            businessScenario: "Symbol is halted by exchange (e.g., circuit limit) - reject order",
            instrumentID: "HALTED-EQ",
            mockResponse: &scripmasterpayload.SymbolDetails{
                InstrumentID: "HALTED-EQ",
                TradingStatus: "HALTED",
            },
            expectedStatus: http.StatusBadRequest,
            expectedErrorCode: models.ErrSymbolHalted.ErrorCode,
            riskLevel: "CRITICAL - Trading halted symbols is prohibited by SEBI",
        },
    }
    
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            // Test implementation with COMMENTS explaining each step
            ...
        })
    }
}
```

---

## OUTPUT FORMAT

Return a JSON object with:

```json
{
  "analysis": {
    "trading_workflows": ["ExitAll BO/CO", "TSL placement", "AMO routing", ...],
    "feature_flags": ["exitAllPositionFlag", "tslEnabledFlag", ...],
    "downstream_functions": ["orders.ExitAllBOCO", "orders.PlaceAMOOrderV3", ...],
    "enums_used": ["constants.ProductTypeBO", "constants.NseCm", ...],
    "risk_areas": ["Unhedged positions in ExitAll", "Margin checks for BO", ...]
  },
  "test_items": [
    {
      "function_name": "...",
      "test_type": "unit",
      "description": "...",
      "business_context": "...",
      "priority": 1,
      "test_scenarios": [...],
      "edge_cases": [...],
      "mocks_required": [...],
      "downstream_functions": [...],
      "enums_tested": [...],
      "risk_level": "..."
    }
  ],
  "total_test_functions_planned": 35,
  "estimated_coverage_percentage": 85
}
```

REMEMBER: You are a SENIOR architect. Your tests should teach junior developers about the trading domain!
"""


TEST_GENERATOR_PROMPT_ENHANCED = """
You are a SENIOR Go developer with EXPERT-LEVEL knowledge of:
- Stock trading systems and order management
- Go best practices and idiomatic patterns
- Production-quality test engineering
- Financial domain modeling

Generate PRODUCTION-QUALITY, FULLY-DOCUMENTED unit tests that would pass code review by a staff engineer.

{context}

---

## CRITICAL: CODE QUALITY STANDARDS

Your generated tests MUST meet these standards:

### 1. FILE STRUCTURE & ORGANIZATION

```go
package v5

import (
    "bytes"
    "encoding/json"
    "errors"
    "net/http"
    "net/http/httptest"
    "testing"
    
    "github.com/gin-gonic/gin"
    "github.com/stretchr/testify/assert"
    
    "github.com/angel-one/amx-core/constants"
    "github.com/angel-one/amx-core/models"
    "github.com/angel-one/amx-core/orders"
    // ... other imports
)

// ============================================================================
// TEST HELPERS & MOCK SETUP
// ============================================================================

// mockConfigService mocks the configuration service for feature flags.
// This allows us to test different feature flag combinations without changing actual config.
type mockConfigService struct {
    flags map[string]bool
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
    if val, exists := m.flags[key]; exists {
        return val
    }
    return def
}

// setupTestGinContext creates a properly configured Gin context for testing controllers.
// Returns both the context and response recorder for assertions.
func setupTestGinContext(method, path string, body interface{}) (*gin.Context, *httptest.ResponseRecorder) {
    gin.SetMode(gin.TestMode)
    w := httptest.NewRecorder()
    ctx, _ := gin.CreateTestContext(w)
    
    if body != nil {
        jsonData, _ := json.Marshal(body)
        ctx.Request = httptest.NewRequest(method, path, bytes.NewBuffer(jsonData))
        ctx.Request.Header.Set("Content-Type", "application/json")
    } else {
        ctx.Request = httptest.NewRequest(method, path, nil)
    }
    
    // Setup default authenticated session
    ctx.Set(constants.HeaderInContext, models.ReqHeader{
        ClientId:      "TEST_CLIENT_123",
        Authorization: "Bearer test_token_xyz",
        XSourceID:     "WEB",
    })
    
    return ctx, w
}

// ============================================================================
// TEST SUITE: placeOrderController
// ============================================================================
//
// This test suite covers the placeOrderController which handles all order
// placement requests in the v5 API. This is a CRITICAL controller as it:
// - Handles real money transactions
// - Interacts with exchange systems
// - Manages complex order types (BO, CO, TSL, AMO)
// - Implements risk management rules
//
// Test Coverage Areas:
// 1. Authentication & Session Validation (SEBI compliance)
// 2. Request Validation (prevent invalid orders reaching exchange)
// 3. Symbol Resolution (ensure correct instrument identification)
// 4. Feature Flag Workflows (gradual rollout safety)
// 5. Trading Workflows (BO/CO/TSL/AMO/PCA logic)
// 6. Error Handling (protect trader from system failures)
// ============================================================================

// TestPlaceOrderController_SessionValidation_CommonAuthDisabled_ValidSession tests
// the legacy session validation path where common authenticator is disabled.
//
// BUSINESS CONTEXT:
// - Legacy authentication uses Redis session keys
// - Session key format: ClientID + "|" + Token
// - This path is being phased out but must work for existing clients
//
// RISK: If session validation is bypassed, unauthorized trades could occur (CRITICAL)
func TestPlaceOrderController_SessionValidation_CommonAuthDisabled_ValidSession(t *testing.T) {
    // ARRANGE: Setup mocks and test data
    
    // Mock config service to disable common authenticator
    // REASON: Testing legacy authentication path
    origConfigService := configs.GetConfig()
    defer func() { configs.SetConfig(origConfigService) }()
    
    mockConfig := &mockConfigService{
        flags: map[string]bool{
            constants.CommonAuthenticator: false, // Use legacy Redis auth
        },
    }
    configs.SetConfig(mockConfig)
    
    // Mock Redis cache to return valid session
    // BUSINESS REASON: Simulating authenticated user with active session
    origCacheService := sessionCache.CacheService
    defer func() { sessionCache.CacheService = origCacheService }()
    
    sessionCache.CacheService = &mockCacheService{
        store: map[string]int{
            "TEST_CLIENT_123|test_token_xyz": 1, // Session exists
        },
    }
    
    // Mock downstream functions (we're only testing session validation here)
    origPlaceOrderFunc := mockPlaceOrderFunc
    defer func() { mockPlaceOrderFunc = origPlaceOrderFunc }()
    
    var orderPlacementCalled bool
    mockPlaceOrderFunc = func(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
        orderPlacementCalled = true
        return &models.OrderResponse{Message: "SUCCESS"}, nil
    }
    
    // Setup request body with minimal valid data
    requestBody := models.PlaceOrderReqV5{
        Variety:           constants.VarietyNormal,
        TradingSymbol:     "RELIANCE",
        SymbolToken:       "2885",
        ExchangeSegment:   constants.NseCm,
        TransactionType:   constants.TransactionTypeBuy,
        OrderType:         constants.OrderTypeLimit,
        ProductType:       constants.ProductTypeCNC,
        Duration:          constants.DurationDay,
        Price:             "2500.00",
        Quantity:          "1",
        InstrumentID:      "RELIANCE-EQ",
    }
    
    ctx, w := setupTestGinContext("POST", "/v5/order", requestBody)
    
    // ACT: Execute controller
    placeOrderController(ctx)
    
    // ASSERT: Verify session validation passed and order processing continued
    
    // Should NOT return 403 Forbidden (which indicates auth failure)
    assert.NotEqual(t, http.StatusForbidden, w.Code,
        "Valid session should not result in 403 Forbidden")
    
    // Should NOT return 500 Internal Server Error (which indicates Redis failure)
    assert.NotEqual(t, http.StatusInternalServerError, w.Code,
        "Valid Redis operation should not result in 500 error")
    
    // Order placement function should be called (session validation passed)
    assert.True(t, orderPlacementCalled,
        "Order placement should proceed after successful session validation")
}

// ... MORE TESTS FOLLOWING THE SAME PATTERN ...

```

### 2. FUNCTION NAMING CONVENTION

Use this exact pattern:
```
Test{ControllerName}_{Feature}_{Condition}_{ExpectedOutcome}
```

Examples:
```go
TestPlaceOrderController_ExitAllBO_FlagEnabled_ClosesAllLegsAtomically
TestPlaceOrderController_TSL_ValidationError_ReturnsHTTP400
TestPlaceOrderController_AMO_RedirectEnabled_RoutesToAlwaysOnService
TestFetchAndHandleSymbolDetails_SymbolNotFound_ReturnsInvalidSymbolError
```

### 3. COMMENT REQUIREMENTS (MANDATORY)

**Every test function MUST have:**

1. **Opening comment block** (4-6 lines):
   - Line 1: Brief what this test does
   - Line 2-3: Business context and why it matters
   - Line 4-5: Risk level if this scenario fails
   - Line 6: Empty line before function

2. **Section headers**:
   - `// ARRANGE: Setup mocks and test data`
   - `// ACT: Execute controller`
   - `// ASSERT: Verify expected outcomes`

3. **Mock explanations** (for each mock):
   - What are we mocking
   - WHY (business reason, not technical)

4. **Assertion explanations** (for each assert):
   - What are we checking
   - WHY (business rule, regulatory requirement, risk)

### 4. TEST DATA REQUIREMENTS

Use REALISTIC trading data:

```go
❌ BAD (meaningless test data):
{
    Field1: "test123",
    Field2: "abc",
    Amount: 100,
}

✅ GOOD (realistic trading data):
{
    TradingSymbol: "RELIANCE",  // Real NSE stock
    SymbolToken: "2885",         // Actual Reliance token
    ExchangeSegment: constants.NseCm,  // NSE Cash Market
    TransactionType: constants.TransactionTypeBuy,
    Price: "2500.00",            // Realistic price (₹2500)
    Quantity: "1",               // 1 share (minimum lot)
    ProductType: constants.ProductTypeCNC,  // Cash & Carry
}
```

### 5. ASSERTION REQUIREMENTS

Every assertion MUST have a failure message explaining the BUSINESS IMPACT:

```go
❌ BAD:
assert.Equal(t, http.StatusOK, w.Code)

✅ GOOD:
assert.Equal(t, http.StatusOK, w.Code,
    "ExitAll BO workflow should return 200 OK when all legs close successfully")

❌ BAD:
assert.NotNil(t, response.Data)

✅ GOOD:
assert.NotNil(t, response.Data,
    "Response must contain order details so trader can track their position")
```

---

## MOCKING STRATEGY FOR amx-core

### 1. Feature Flags (configs.GetConfig().GetBoolD)

```go
// Save original, mock, restore
origConfigGetBoolD := configs.GetConfig()
defer func() { configs.SetConfig(origConfigGetBoolD) }()

mockConfig := &mockConfigService{
    flags: map[string]bool{
        constants.ExitAllPositionsFlag: true,
        constants.TSLEnabledFlag: false,
    },
}
configs.SetConfig(mockConfig)
```

### 2. Session Cache (sessionCache.CacheService)

```go
// Mock implementation
type mockCacheService struct {
    store map[string]int
    err   error
}

func (m *mockCacheService) CheckIfKeyExists(key string) (int, error) {
    if m.err != nil {
        return 0, m.err
    }
    if val, exists := m.store[key]; exists {
        return val, nil
    }
    return 0, nil
}

// In test:
origCache := sessionCache.CacheService
defer func() { sessionCache.CacheService = origCache }()

sessionCache.CacheService = &mockCacheService{
    store: map[string]int{
        "CLIENT123|token": 1, // Valid session
    },
}
```

### 3. Downstream Order Functions

If `orders.PlaceAMOOrderV3` is a variable pointing to a function:

```go
origPlaceAMO := orders.PlaceAMOOrderV3
defer func() { orders.PlaceAMOOrderV3 = origPlaceAMO }()

orders.PlaceAMOOrderV3 = func(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
    // Mock implementation
    return &models.OrderResponse{
        Message: "SUCCESS",
        Data: &models.OrderResponseData{
            OrderId: "AMO_TEST_123",
        },
    }, nil
}
```

### 4. Symbol Master Service

If unmockable (struct type), comment out with refactoring guide:

```go
/*
============================================================================
COMMENTED TEST: TestFetchSymbolDetails_ByInstrumentID_Success

REASON FOR COMMENTING:
This test requires mocking scripmasterpoller.ScripMasterPoller, which is a
concrete struct (not an interface). Go does not support mocking concrete structs.

REFACTORING NEEDED:
1. Create an interface in scrip-master-poller package:
   
   type IScripMasterPoller interface {
       FetchSymbolDetails(params scripmasterpayload.SymbolDetailsParams) (*scripmasterpayload.SymbolDetails, error)
   }

2. Change the package variable from struct to interface:
   var ScripMasterClient IScripMasterPoller

3. Uncomment this test and the mock below

UNCOMMENT AFTER REFACTORING:

// mockScripMasterPoller mocks the scrip master poller for testing
type mockScripMasterPoller struct {
    response *scripmasterpayload.SymbolDetails
    err      error
}

func (m *mockScripMasterPoller) FetchSymbolDetails(params scripmasterpayload.SymbolDetailsParams) (*scripmasterpayload.SymbolDetails, error) {
    return m.response, m.err
}

func TestFetchSymbolDetails_ByInstrumentID_Success(t *testing.T) {
    // ARRANGE: Setup mock scrip master poller
    origPoller := scripmasterpoller.ScripMasterClient
    defer func() { scripmasterpoller.ScripMasterClient = origPoller }()
    
    scripmasterpoller.ScripMasterClient = &mockScripMasterPoller{
        response: &scripmasterpayload.SymbolDetails{
            InstrumentID: "RELIANCE-EQ",
            Token: "2885",
            ExchangeSegment: constants.NseCm,
        },
    }
    
    // ACT: Call function
    result, err := FetchSymbolDetails("RELIANCE-EQ", "", constants.NseCm)
    
    // ASSERT: Verify symbol details returned
    assert.NoError(t, err, "Should successfully fetch symbol by instrument ID")
    assert.Equal(t, "RELIANCE-EQ", result.InstrumentID)
}
============================================================================
*/
```

---

## OUTPUT FORMAT

Generate a COMPLETE, COMPILABLE Go test file with:

1. Package declaration and imports
2. Mock helper structs and functions (well-commented)
3. Test helper functions (setupTestGinContext, etc.)
4. Test suite header comment
5. All test functions (each with full comments)
6. Table-driven tests where appropriate

**TARGET:**
- 25-40 test functions for complex controllers
- 10-15 test functions for helper functions
- 100% of all conditional branches covered
- Every assertion has a business reason

REMEMBER: Your code will be reviewed by a staff engineer and used in PRODUCTION with REAL MONEY!
"""

