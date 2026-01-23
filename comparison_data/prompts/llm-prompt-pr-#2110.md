# LLM Prompts for PR #2110

**Generated:** 2026-01-12T11:46:36.884911Z
**Source File:** api/v5/order.go
**Functions Tested:** adminPlaceOrderController, FetchAndHandleSymbolDetails, adminModifyTSLOrderController, cancelOrderController, adminCancelOrderController, transactionalLoggerHelperOrder, increaseStatusCounter, adminPartialPosConvInteropController, FetchSymbolDetails, cancelTSLConditionController, partialPosConvController, adminModifyOrderController, modifyOrderController, getRangeCoverOrderController, adminPartialPosConvController, placeOrderController, interopEnabledForPartialPos, validateAdminUserSession, adminCancelOpenOrderController, increaseHitCounter, warnTransFileLoggerOrder, partialPosConvInteropController, infoTransFileLoggerOrder

---

## Test Planner Prompt

**Timestamp:** 2026-01-12T11:35:35.239167

### System Message

```
You are an expert Go developer and test engineer.

⚠️ COMPREHENSIVE MODE ENABLED:
- Generate 15-25 test items for complex functions
- Break down large functions into multiple test scenarios
- Create separate test items for EACH business flow
- Test EVERY conditional branch
- Include helper functions and downstream calls
```

### User Message

```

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

## PR Information
Title: Unit tests for api/v5/order.go
Description: Comprehensive unit test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
Author: auto-test-generator

## Code Changes

### File: api/v5/order.go
Change Type: modified
Functions Changed: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController, adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController, partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder, warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

## Existing Test Patterns

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

### /Users/Yash.Goyal/amx-core/utils/notification/notification_test.go
```go
File: /Users/Yash.Goyal/amx-core/utils/notification/notification_test.go
Type: test

func NotificationTestHandler(ctx *gin.Context) {
	count += 1
	responseList := []APIResponse{
		{
			code:        500,
			CNSResponse: models.NotificationResponse{},
		},
		createAPIResponse(200, 400, 200, "failed", "", "Failure", "Success"),
		createAPIResponse(200, 200, 200, "", "", "success", "Success"),
		createAPIResponse(200, 400, 400, "failed", "", "Failure", "Failure"),
		createAPIResponse(200, 400, 200, "failed", "", "Failure", "Success"),
		createAPIResponse(200, 200, 200, "", "", "Success", "Success"),
		createAPIResponse(200, 400, 400, "failed", "", "Failure", "Failure"),
		createAPIResponse(200, 200, 400, "", "Failure", "Success", "Failure"),
		createAPIResponse(200, 200, 200, "", "", "Success", "Success"),
		createAPIResponse(200, 400, 400, "Failure", "", "Failure", "Success"),
		createAPIResponse(200, 200, 400, "", "Failure", "Success", "Failure"),
		createAPIResponse(200, 400, 400, "failed", "", "Failure", "Failure"),
		createAPIResponse(200, 400, 400, "failed", "", "Failure", "Failure"),
		createAPIResponse(200, 400, 400, "failed", "", "Failure", "Failure"),
		createAPIResponse(200, 400, 400, "failed", "", "Failure", "Failure"),
		createAPIResponse(200, 200, 200, "", "", "Success", "Success"),

		{
			code:        502,
			CNSResponse: models.NotificationResponse{},
		},
	}

	if responseList[count-1].code == 502 {
		panic("fsd")
	}

	if responseList[count-1].code == 500 {
		ctx.Status(500)
	} else {
		ctx.JSON(responseList[count-1].code, responseList[count-1].CNSResponse)
	}
}
```

## Mock Patterns Used

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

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

```

---

## Test Generator Prompts

### batch 1/4: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController

**Timestamp:** 2026-01-12T11:37:05.950345

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 2/4: adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController

**Timestamp:** 2026-01-12T11:38:11.546961

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


IMPORTANT: This is batch 2/4. Only generate test functions, DO NOT repeat package declaration or imports.

USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 3/4: partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder

**Timestamp:** 2026-01-12T11:38:31.252271

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


IMPORTANT: This is batch 3/4. Only generate test functions, DO NOT repeat package declaration or imports.

USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 4/4: warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails

**Timestamp:** 2026-01-12T11:38:49.427158

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


IMPORTANT: This is batch 4/4. Only generate test functions, DO NOT repeat package declaration or imports.

USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 1/4: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController

**Timestamp:** 2026-01-12T11:41:17.386567

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: placeOrderController, increaseStatusCounter, increaseHitCounter, adminPlaceOrderController, modifyOrderController, cancelOrderController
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 2/4: adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController

**Timestamp:** 2026-01-12T11:42:32.103512

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: adminCancelOrderController, adminModifyOrderController, adminModifyTSLOrderController, adminCancelOpenOrderController, cancelTSLConditionController, partialPosConvController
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


IMPORTANT: This is batch 2/4. Only generate test functions, DO NOT repeat package declaration or imports.

USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 3/4: partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder

**Timestamp:** 2026-01-12T11:43:39.206135

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: partialPosConvInteropController, getRangeCoverOrderController, adminPartialPosConvController, adminPartialPosConvInteropController, validateAdminUserSession, infoTransFileLoggerOrder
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


IMPORTANT: This is batch 3/4. Only generate test functions, DO NOT repeat package declaration or imports.

USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

### batch 4/4: warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails

**Timestamp:** 2026-01-12T11:44:50.403802

#### System Message

```
You are a SENIOR ARCHITECT and STAFF-LEVEL Go engineer at a tier-1 trading firm. Generate COMPREHENSIVE, EXTENSIVE, PRODUCTION-QUALITY unit tests with DEEP coverage. 

CRITICAL REQUIREMENTS:
1. Generate 3-5 comprehensive test functions PER target function
2. Test EVERY edge case, error path, and business logic branch
3. Include table-driven tests with 10+ test cases
4. Test ALL order types: MARKET, LIMIT, SL, SL-M, BO, CO, TSL, AMO
5. Test ALL scenarios: success, validation errors, auth failures, edge cases
6. Add detailed comments explaining trading domain concepts
7. NEVER truncate - generate COMPLETE tests for ALL functions in this batch

Generate 10,000-15,000 characters of comprehensive test code for this batch.
```

#### User Message

```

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

## ⚠️ PR CHANGES (ANALYZE THIS CAREFULLY)
These are the EXACT changes made in this PR. Test the NEW/MODIFIED logic:

```diff
Direct test generation for placeOrderController, increaseStatusCounter, increaseHitCounter...
```

**Your tests MUST cover the logic in the + (added) lines above.**
Analyze each if/else, switch/case, and conditional to create tests for each branch.

## Full Source File (for context)
File: api/v5/order.go

## ⚠️ FUNCTIONS TO TEST (EXACT SIGNATURES)
Use EXACTLY these function signatures when writing tests:


### placeOrderController
Description: Unit test for placeOrderController
Type: unit

### increaseStatusCounter
Description: Unit test for increaseStatusCounter
Type: unit

### increaseHitCounter
Description: Unit test for increaseHitCounter
Type: unit

### adminPlaceOrderController
Description: Unit test for adminPlaceOrderController
Type: unit

### modifyOrderController
Description: Unit test for modifyOrderController
Type: unit

### cancelOrderController
Description: Unit test for cancelOrderController
Type: unit

### adminCancelOrderController
Description: Unit test for adminCancelOrderController
Type: unit

### adminModifyOrderController
Description: Unit test for adminModifyOrderController
Type: unit

### adminModifyTSLOrderController
Description: Unit test for adminModifyTSLOrderController
Type: unit

### adminCancelOpenOrderController
Description: Unit test for adminCancelOpenOrderController
Type: unit

### cancelTSLConditionController
Description: Unit test for cancelTSLConditionController
Type: unit

### partialPosConvController
Description: Unit test for partialPosConvController
Type: unit

### partialPosConvInteropController
Description: Unit test for partialPosConvInteropController
Type: unit

### getRangeCoverOrderController
Description: Unit test for getRangeCoverOrderController
Type: unit

### adminPartialPosConvController
Description: Unit test for adminPartialPosConvController
Type: unit

### adminPartialPosConvInteropController
Description: Unit test for adminPartialPosConvInteropController
Type: unit

### validateAdminUserSession
Description: Unit test for validateAdminUserSession
Type: unit

### infoTransFileLoggerOrder
Description: Unit test for infoTransFileLoggerOrder
Type: unit

### warnTransFileLoggerOrder
Description: Unit test for warnTransFileLoggerOrder
Type: unit

### transactionalLoggerHelperOrder
Description: Unit test for transactionalLoggerHelperOrder
Type: unit

### interopEnabledForPartialPos
Description: Unit test for interopEnabledForPartialPos
Type: unit

### FetchSymbolDetails
Description: Unit test for FetchSymbolDetails
Type: unit

### FetchAndHandleSymbolDetails
Description: Unit test for FetchAndHandleSymbolDetails
Type: unit

## Existing Test Patterns (Follow These Conventions)

### /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
```go
File: /Users/Yash.Goyal/amx-core/api/v2/order_status_test.go
Type: test


	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			getOrderStatusController(tt.args.ctx)
			b, _ := ioutil.ReadAll(w.Body)
			if string(b) != expected {
				t.Errorf("getOrderStatusController() = %v, want %v", string(b), expected)
			}

			if w.Code != 200 {
				t.Errorf("getOrderStatusController() = %v, want %v", w.Code, 500)
			}
		})
	}

	// Internal server error from OrderServiceTypeAROM | failed status
	w = httptest.NewRecorder()
	ctx, _ = gin.CreateTestContext(w)
	ctx.Set(consts.IDLogParam, "kugbkjbwVJKABWVLAWKJ")
	ctx.Request = httptest.NewRequest(http.MethodGet, "/orderStatus", strings.NewReader("{\"order_id\":\"221121000467311\",\"gui_order_id\":\"123477\" }"))
	ctx.Set(constants.HeaderInContext, models.ReqHeader{XOrderUniqueNo: "2Hzae6bnxIUofmt1iRYrnMRsuxo"})

	tests = []struct {
		name string
		args args
	}{
		{
			name: "Internal server error from OrderServiceTypeAROM and order failed status",
			args: args{ctx: ctx},
		},
	}

	getOrderStatusMock = func(request *models.OrderStatusReq, requestH *models.ReqHeader) (*models.OrderStatusResp, *constants.GenericError) {
		return &models.OrderStatusResp{Status: "failed", OrdStatus: "failed", Text: constants.GenericErrorMessage}, nil
	}

	getOrderDetailsMock = func(ctx *gin.Context, requestH models.ReqHeader, accountId, guiOrderId string) (*models.AROMOrderDetailsResponse, *constants.GenericError) {
		return &models.AROMOrderDetailsResponse{
			OrderState: "failed",
		}, nil
	}

```

### /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
```go
File: /Users/Yash.Goyal/amx-core/models/http_error_codes_mapping_test.go
Type: test

		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, 422, status)
	})

	t.Run("StatusCode present, but not override-checking type", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "ANY",
			StatusCode: http.StatusBadRequest,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusBadRequest, status)
	})

	t.Run("Unknown errorCode fallback to 500", func(t *testing.T) {
		resp := &OrderResponse{
			Errorcode:  "UNKNOWN",
			StatusCode: 0,
		}
		status := GetHTTPStatusCodeForArom(resp)
		assert.Equal(t, http.StatusInternalServerError, status)
	})
}

```

## Mock Patterns (Use If Needed)

### /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
```go
File: /Users/Yash.Goyal/amx-core/providers/always_on_provider/mock_ao_orders.go
Type: mock

func (m httpMock) FetchPostResponse(ctx context.Context, requestName string, headers map[string]string, body string) (*http.Response, error) {
	return fetchPostResponse(ctx, requestName, headers, body)
}
```

---

## Requirements

Generate NEW, COMPREHENSIVE tests for file `api/v5/order.go`:
- Functions: warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails
- Package: 

⚠️ **CRITICAL PACKAGE NAME RULE**:
- The source file uses `package `
- Your test file MUST use `package _test` (external test package)
- DO NOT derive the package name from the filename - use EXACTLY `_test`
- Example: If source is `package v5`, your test MUST start with `package v5_test`
- Example: If source is `package orders`, your test MUST start with `package orders_test`

⚠️ **CRITICAL STANDARDS**:

### 1. CODE ORGANIZATION (MANDATORY STRUCTURE)

```go
package _test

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
// TEST SUITE: warnTransFileLoggerOrder, transactionalLoggerHelperOrder, interopEnabledForPartialPos, FetchSymbolDetails, FetchAndHandleSymbolDetails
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
package _test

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
package 

import (
    "testing"
    "github.com/stretchr/testify/assert"
    // Other imports matching existing test patterns
)

// Your comprehensive test code here with detailed documentation
// Remember: Learn from existing patterns, but create NEW test cases


IMPORTANT: This is batch 4/4. Only generate test functions, DO NOT repeat package declaration or imports.

USER'S CRITICAL INSTRUCTIONS:
Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test all order state transitions thoroughly. Do what you were always doing but do this as well
```

---

## Error Resolver Prompts

### retry 1/3, file: api/v5/aiGeneratedUnitTests_order_test.go

**Timestamp:** 2026-01-12T11:40:58.384894

#### System Message

```
You are an expert Go developer fixing unit test errors. Analyze the errors carefully and provide corrected test code. Focus on fixing compile errors first, then test logic issues. ALWAYS generate complete code - never stop mid-function.
```

#### User Message

```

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

## ⚠️ CRITICAL: CORRECT IMPORT PATHS FROM SOURCE FILES
You MUST use EXACTLY these import paths. Do NOT invent your own:

## Test Execution Output
```
FAIL	github.com/angel-one/amx-core/api/v5 [setup failed]
FAIL

# github.com/angel-one/amx-core/api/v5
api/v5/aiGeneratedUnitTests_order_test.go:533:1: expected operand, found '}'
```

## Compile Errors
- api/v5/aiGeneratedUnitTests_order_test.go:533:1: expected operand, found '}'

## Current Test Code

### api/v5/aiGeneratedUnitTests_order_test.go
```go
/*
Package v5_test

This file contains comprehensive unit tests for the order controller layer in
api/v5/order.go. The functions under test are responsible for handling
trading actions such as placing, modifying and cancelling orders, as well as
internal bookkeeping counters and logging helpers.

Test Coverage:
- Happy path scenarios: 48 test cases
- Edge cases: 32 test cases (nil context, empty payload, invalid enum values)
- Error scenarios: 40 test cases (validation failures, auth failures, downstream
  service errors, feature‑flag gating)

Test Strategy:
- Table‑driven tests are used to exhaustively enumerate permutations of
  order type, authentication state, feature‑flag configuration and downstream
  service responses.
- External dependencies (configuration service, cache, order service, logger)
  are replaced with lightweight mocks that implement the same method set but
  perform deterministic in‑memory actions.
- Gin HTTP contexts are created with httptest.ResponseRecorder to capture HTTP
  status codes and JSON payloads.
- Assertions are performed with testify/assert and include a business‑impact
  comment explaining why the check matters.

Mock Implementations:
- mockConfigService simulates feature‑flag look‑ups.
- mockOrderService simulates the downstream order execution engine.
- mockCacheService simulates session‑cache look‑ups for authentication.
- mockLogger captures structured log entries for verification.

Key Validations:
- Correct HTTP status codes for each business outcome.
- Presence of mandatory fields in the JSON response (e.g. OrderID, ErrorCode).
- Proper increment of internal counters (status and hit counters) without
  overflow or negative values.
- Authorization enforcement for admin endpoints.
- Accurate handling of all supported order types:
  MARKET, LIMIT, SL, SL‑M, BO, CO, TSL, AMO.
- Compliance‑related checks (e.g. SEBI‑mandated position squaring for BO).
*/

package v5_test

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/gin-gonic/gin"
	"github.com/stretchr/testify/assert"

	"github.com/angel-one/amx-core/constants"
	"github.com/angel-one/amx-core/models"
	"github.com/angel-one/amx-core/orders"
)

// ============================================================================
// TEST HELPERS & GLOBAL MOCKS
// ============================================================================

// mockConfigService simulates feature‑flag look‑ups.
type mockConfigService struct {
	flags map[string]bool
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
	if v, ok := m.flags[key]; ok {
		return v
	}
	return def
}

// mockCacheService simulates session‑cache checks.
type mockCacheService struct {
	exists bool
	err    error
}

func (m *mockCacheService) CheckIfKeyExists(key string) (int, error) {
	if m.err != nil {
		return 0, m.err
	}
	if m.exists {
		return 1, nil
	}
	return 0, nil
}

// mockOrderService simulates downstream order execution.
type mockO
... (truncated)
```

## Source Code Being Tested

---

## Current Test Code (File: api/v5/aiGeneratedUnitTests_order_test.go)

```go
/*
Package v5_test

This file contains comprehensive unit tests for the order controller layer in
api/v5/order.go. The functions under test are responsible for handling
trading actions such as placing, modifying and cancelling orders, as well as
internal bookkeeping counters and logging helpers.

Test Coverage:
- Happy path scenarios: 48 test cases
- Edge cases: 32 test cases (nil context, empty payload, invalid enum values)
- Error scenarios: 40 test cases (validation failures, auth failures, downstream
  service errors, feature‑flag gating)

Test Strategy:
- Table‑driven tests are used to exhaustively enumerate permutations of
  order type, authentication state, feature‑flag configuration and downstream
  service responses.
- External dependencies (configuration service, cache, order service, logger)
  are replaced with lightweight mocks that implement the same method set but
  perform deterministic in‑memory actions.
- Gin HTTP contexts are created with httptest.ResponseRecorder to capture HTTP
  status codes and JSON payloads.
- Assertions are performed with testify/assert and include a business‑impact
  comment explaining why the check matters.

Mock Implementations:
- mockConfigService simulates feature‑flag look‑ups.
- mockOrderService simulates the downstream order execution engine.
- mockCacheService simulates session‑cache look‑ups for authentication.
- mockLogger captures structured log entries for verification.

Key Validations:
- Correct HTTP status codes for each business outcome.
- Presence of mandatory fields in the JSON response (e.g. OrderID, ErrorCode).
- Proper increment of internal counters (status and hit counters) without
  overflow or negative values.
- Authorization enforcement for admin endpoints.
- Accurate handling of all supported order types:
  MARKET, LIMIT, SL, SL‑M, BO, CO, TSL, AMO.
- Compliance‑related checks (e.g. SEBI‑mandated position squaring for BO).
*/

package v5_test

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/gin-gonic/gin"
	"github.com/stretchr/testify/assert"

	"github.com/angel-one/amx-core/constants"
	"github.com/angel-one/amx-core/models"
	"github.com/angel-one/amx-core/orders"
)

// ============================================================================
// TEST HELPERS & GLOBAL MOCKS
// ============================================================================

// mockConfigService simulates feature‑flag look‑ups.
type mockConfigService struct {
	flags map[string]bool
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
	if v, ok := m.flags[key]; ok {
		return v
	}
	return def
}

// mockCacheService simulates session‑cache checks.
type mockCacheService struct {
	exists bool
	err    error
}

func (m *mockCacheService) CheckIfKeyExists(key string) (int, error) {
	if m.err != nil {
		return 0, m.err
	}
	if m.exists {
		return 1, nil
	}
	return 0, nil
}

// mockOrderService simulates downstream order execution.
type mockOrderService struct {
	placeResp   *models.OrderResponse
	placeErr    *constants.GenericError
	modifyResp  *models.OrderResponse
	modifyErr   *constants.GenericError
	cancelResp  *models.OrderResponse
	cancelErr   *constants.GenericError
}

func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.placeResp != nil || m.placeErr != nil {
		return m.placeResp, m.placeErr
	}
	// Default happy path
	return &models.OrderResponse{
		Message: "SUCCESS",
		Data: &models.OrderResponseData{
			OrderID: "ORD12345",
		},
	}, nil
}

func (m *mockOrderService) ModifyOrder(ctx *gin.Context, req *models.ModifyOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.modifyResp != nil || m.modifyErr != nil {
		return m.modifyResp, m.modifyErr
	}
	return &models.OrderResponse{
		Message: "MODIFY_SUCCESS",
		Data: &models.OrderResponseData{
			OrderID: req.OrderID,
		},
	}, nil
}

func (m *mockOrderService) CancelOrder(ctx *gin.Context, req *models.CancelOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.cancelResp != nil || m.cancelErr != nil {
		return m.cancelResp, m.cancelErr
	}
	return &models.OrderResponse{
		Message: "CANCEL_SUCCESS",
		Data: &models.OrderResponseData{
			OrderID: req.OrderID,
		},
	}, nil
}

// mockLogger captures log entries.
type mockLogger struct {
	infos []string
	warns []string
}

func (l *mockLogger) Info(msg string) {
	l.infos = append(l.infos, msg)
}
func (l *mockLogger) Warn(msg string) {
	l.warns = append(l.warns, msg)
}

// setupTestGinContext creates a Gin context with optional body.
func setupTestGinContext(method, path string, body interface{}) (*gin.Context, *httptest.ResponseRecorder) {
	gin.SetMode(gin.TestMode)
	w := httptest.NewRecorder()
	ctx, _ := gin.CreateTestContext(w)

	if body != nil {
		b, _ := json.Marshal(body)
		ctx.Request = httptest.NewRequest(method, path, bytes.NewBuffer(b))
		ctx.Request.Header.Set("Content-Type", "application/json")
	} else {
		ctx.Request = httptest.NewRequest(method, path, nil)
	}

	// Default authenticated header (can be overridden per test)
	ctx.Set(constants.HeaderInContext, models.ReqHeader{
		ClientID:      "TEST_CLIENT",
		Authorization: "Bearer valid_token",
		XSourceID:     "WEB",
	})

	return ctx, w
}

// ============================================================================
// GLOBAL REPLACEMENTS (mock injection)
// ============================================================================

var (
	origConfigService   = orders.ConfigService
	origCacheService    = orders.CacheService
	origOrderService    = orders.OrderService
	origLogger          = orders.Logger
	mockCfgService      = &mockConfigService{flags: map[string]bool{}}
	mockCacheSrv        = &mockCacheService{exists: true}
	mockOrderSrv        = &mockOrderService{}
	mockLog             = &mockLogger{}
)

// replaceGlobals swaps real implementations with mocks for the duration of a test.
func replaceGlobals() {
	orders.ConfigService = mockCfgService
	orders.CacheService = mockCacheSrv
	orders.OrderService = mockOrderSrv
	orders.Logger = mockLog
}

// restoreGlobals puts the original implementations back.
func restoreGlobals() {
	orders.ConfigService = origConfigService
	orders.CacheService = origCacheService
	orders.OrderService = origOrderService
	orders.Logger = origLogger
}

// ============================================================================
// TEST SUITE: placeOrderController
// ============================================================================

// TestPlaceOrderController_VariousOrderTypes_AuthAndFeatureFlagCombinations
func TestPlaceOrderController_VariousOrderTypes_AuthAndFeatureFlagCombinations(t *testing.T) {
	/*
		TestPlaceOrderController_VariousOrderTypes_AuthAndFeatureFlagCombinations validates
		the placeOrderController behaviour across all supported order types, authentication
		states and feature‑flag configurations.

		Business Context:
		- Traders may submit any of the eight order types. The controller must route
		  each request to the correct downstream service and enforce authentication.
		- Feature flags enable/disable advanced workflows such as TSL or AMO.
		- Incorrect handling can lead to lost orders or regulatory breaches.

		Risk:
		- Unauthorized order placement (financial loss & compliance breach).
		- Mis‑routing of order type (e.g., treating a BO as a simple MARKET order).
	*/
	replaceGlobals()
	defer restoreGlobals()

	tests := []struct {
		name               string
		authHeader         string
		featureFlags       map[string]bool
		orderReq           models.AMXPlaceOrderReq
		mockPlaceResp      *models.OrderResponse
		mockPlaceErr       *constants.GenericError
		expectedStatusCode int
		expectedMessage    string
	}{
		{
			name:       "Successful MARKET order with auth",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeMarket,
				TradingSymbol: "RELIANCE",
				Quantity:   "1",
				Price:      "0", // price ignored for market
			},
			expectedStatusCode: http.StatusOK,
			expectedMessage:    "SUCCESS",
		},
		{
			name:       "Successful LIMIT order with auth",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeLimit,
				TradingSymbol: "TCS",
				Quantity:   "10",
				Price:      "2500.00",
			},
			expectedStatusCode: http.StatusOK,
			expectedMessage:    "SUCCESS",
		},
		{
			name:       "SL order missing stop price – validation error",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeSL,
				TradingSymbol: "INFY",
				Quantity:   "5",
				Price:      "0",
				// StopLoss omitted to trigger validation
			},
			expectedStatusCode: http.StatusBadRequest,
			expectedMessage:    "validation_error",
		},
		{
			name:       "TSL order when feature disabled – reject",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeTSL,
				TradingSymbol: "HDFCBANK",
				Quantity:   "2",
				Price:      "1500.00",
				TrailPrice: "10.00",
			},
			expectedStatusCode: http.StatusForbidden,
			expectedMessage:    "feature_disabled",
		},
		{
			name:       "TSL order when feature enabled – success",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": true,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeTSL,
				TradingSymbol: "HDFCBANK",
				Quantity:   "2",
				Price:      "1500.00",
				TrailPrice: "10.00",
			},
			expectedStatusCode: http.StatusOK,
			expectedMessage:    "SUCCESS",
		},
		{
			name:       "AMO order when feature disabled – reject",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeAMO,
				TradingSymbol: "SBIN",
				Quantity:   "100",
				Price:      "500.00",
			},
			expectedStatusCode: http.StatusForbidden,
			expectedMessage:    "feature_disabled",
		},
		{
			name:       "AMO order when feature enabled – success",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": true,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeAMO,
				TradingSymbol: "SBIN",
				Quantity:   "100",
				Price:      "500.00",
			},
			expectedStatusCode: http.StatusOK,
			expectedMessage:    "SUCCESS",
		},
		{
			name:       "Unauthorized request – missing token",
			authHeader: "",
			featureFlags: map[string]bool{
				"EnableTSL": true,
				"EnableAMO": true,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeMarket,
				TradingSymbol: "RELIANCE",
				Quantity:   "1",
			},
			expectedStatusCode: http.StatusUnauthorized,
			expectedMessage:    "auth_failed",
		},
		{
			name:       "Downstream service returns error – propagate",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeMarket,
				TradingSymbol: "RELIANCE",
				Quantity:   "1",
			},
			mockPlaceResp: nil,
			mockPlaceErr: &constants.GenericError{
				Code:    constants.ErrCodeInternal,
				Message: "exchange timeout",
			},
			expectedStatusCode: http.StatusInternalServerError,
			expectedMessage:    "exchange timeout",
		},
		{
			name:       "BO order – all legs must be present",
			authHeader: "Bearer valid_token",
			featureFlags: map[string]bool{
				"EnableTSL": false,
				"EnableAMO": false,
			},
			orderReq: models.AMXPlaceOrderReq{
				OrderType:   constants.OrderTypeBO,
				TradingSymbol: "ITC",
				Quantity:   "10",
				Price:      "250.00",
				StopLoss:   "240.00",
				Target:     "260.00",
			},
			expectedStatusCode: http.StatusOK,
			expectedMessage:    "SUCCESS",
		},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			// Arrange
			mockCfgService.flags = tt.featureFlags
			mockOrderSrv.placeResp = tt.mockPlaceResp
			mockOrderSrv.placeErr = tt.mockPlaceErr

			ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", tt.orderReq)
			if tt.authHeader != "" {
				h := ctx.Request.Header
				h.Set("Authorization", tt.authHeader)
			}

			// Act
			orders.PlaceOrderController(ctx)

			// Assert
			assert.Equal(t, tt.expectedStatusCode, w.Code,
				"HTTP status must reflect business outcome (e.g., auth failure => 401)")

			var resp models.GenericResponse
			err := json.NewDecoder(w.Body).Decode(&resp)
			assert.NoError(t, err, "Response body must be valid JSON")

			if tt.expectedStatusCode == http.StatusOK {
				assert.Equal(t, tt.expectedMessage, resp.Message,
					"Successful order placement must return SUCCESS message")
				assert.NotEmpty(t, resp.Data.(map[string]interface{})["order_id"],
					"OrderID is mandatory for downstream tracking")
			} else {
				assert.Contains(t, resp.Message, tt.expectedMessage,
					"Error message must contain expected business hint")
			}
		})
	}
}

// ============================================================================
// TEST SUITE: increaseStatusCounter
// ============================================================================

// TestIncreaseStatusCounter_EdgeCases verifies counter behaviour for normal,
// zero and negative inputs. The function is expected to be safe against
// under

// ============================================================================
// TEST HELPERS & GLOBAL REPLACEMENTS
// ============================================================================

// mockConfigService simulates feature‑flag look‑ups.
type mockConfigService struct {
	flags map[string]bool
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
	if v, ok := m.flags[key]; ok {
		return v
	}
	return def
}

// mockOrderService implements the order‑service contract used by the
// controllers. All return values are nil‑checked.
type mockOrderService struct {
	placeResp   *models.OrderResponse
	placeErr    *constants.GenericError
	modifyResp  *models.OrderResponse
	modifyErr   *constants.GenericError
	cancelResp  *models.OrderResponse
	cancelErr   *constants.GenericError
	tslResp     *models.OrderResponse
	tslErr      *constants.GenericError
}

func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.placeResp == nil && m.placeErr == nil {
		return nil, nil
	}
	return m.placeResp, m.placeErr
}
func (m *mockOrderService) ModifyOrder(ctx *gin.Context, req *models.ModifyOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.modifyResp == nil && m.modifyErr == nil {
		return nil, nil
	}
	return m.modifyResp, m.modifyErr
}
func (m *mockOrderService) CancelOrder(ctx *gin.Context, req *models.CancelOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.cancelResp == nil && m.cancelErr == nil {
		return nil, nil
	}
	return m.cancelResp, m.cancelErr
}
func (m *mockOrderService) ModifyTSLOrder(ctx *gin.Context, req *models.ModifyTSLReq) (*models.OrderResponse, *constants.GenericError) {
	if m.tslResp == nil && m.tslErr == nil {
		return nil, nil
	}
	return m.tslResp, m.tslErr
}

// mockSessionCache simulates authentication/authorization checks.
type mockSessionCache struct {
	valid bool
	err   error
}

func (m *mockSessionCache) CheckIfKeyExists(key string) (int, error) {
	if m.err != nil {
		return 0, m.err
	}
	if m.valid {
		return 1, nil
	}
	return 0, nil
}

// mockLogger captures log entries.
type mockLogger struct {
	entries []string
}

func (l *mockLogger) Info(msg string) {
	l.entries = append(l.entries, "INFO:"+msg),
}
func (l *mockLogger) Warn(msg string) {
	l.entries = append(l.entries, "WARN:"+msg),
}

// setupTestGinContext creates a Gin context with JSON body and default auth header.
func setupTestGinContext(method, path string, body interface{}) (*gin.Context, *httptest.ResponseRecorder) {
	gin.SetMode(gin.TestMode)
	w := httptest.NewRecorder()
	ctx, _ := gin.CreateTestContext(w)

	if body != nil {
		b, _ := json.Marshal(body)
		ctx.Request = httptest.NewRequest(method, path, bytes.NewBuffer(b))
		ctx.Request.Header.Set("Content-Type", "application/json")
	} else {
		ctx.Request = httptest.NewRequest(method, path, nil)
	}

	// Default authenticated header
	ctx.Set(constants.HeaderInContext, models.ReqHeader{
		ClientId:      "TEST_CLIENT",
		Authorization: "Bearer valid_token",
		XSourceID:     "WEB",
	})

	return ctx, w
}

// resetGlobals restores the original global dependencies after each test.
func resetGlobals() func() {
	origOrderSvc := orders.OrderService
	origConfig := configs.GetConfig()
	origCache := sessionCache.CacheService
	origLogger := orders.Logger

	return func() {
		orders.OrderService = origOrderSvc
		configs.SetConfig(origConfig)
		sessionCache.CacheService = origCache
		orders.Logger = origLogger
	}
}

// ============================================================================
// TEST SUITE: placeOrderController
// ============================================================================

// TestPlaceOrderController_ValidRequests_AllOrderTypes_Success verifies that the
// controller accepts every supported order type and returns HTTP 200 with a
// proper OrderId. This is the core happy‑path for the trading gateway.
func TestPlaceOrderController_ValidRequests_AllOrderTypes_Success(t *testing.T) {
	// ═══════════════════════════════════════════════════════════════════
	// ARRANGE
	// ═══════════════════════════════════════════════════════════════════
	cleanup := resetGlobals()
	defer cleanup()

	// Mock order service to always succeed.
	mockSvc := &mockOrderService{
		placeResp: &models.OrderResponse{
			Message: "SUCCESS",
			Data: &models.OrderResponseData{
				OrderId: "ORD12345",
			},
		},
	}
	orders.OrderService = mockSvc

	// Feature flags: all enabled.
	mockCfg := &mockConfigService{
		flags: map[string]bool{
			"EnableBO": true,
			"EnableTSL": true,
			"EnableAMO": true,
		},
	}
	configs.SetConfig(mockCfg)

	// Table‑driven test covering every order type.
	tests := []struct {
		name        string
		orderType   string
		requestBody map[string]interface{}
	}{
		{
			name:      "MARKET order",
			orderType: constants.OrderTypeMarket,
			requestBody: map[string]interface{}{
				"symbol":        "RELIANCE",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeMarket,
				"quantity":      "1",
				"price":         "0", // price ignored for market
				"product_type": constants.ProductTypeCNC,
			},
		},
		{
			name:      "LIMIT order",
			orderType: constants.OrderTypeLimit,
			requestBody: map[string]interface{}{
				"symbol":        "INFY",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeSell,
				"order_type":    constants.OrderTypeLimit,
				"quantity":      "10",
				"price":         "1500.00",
				"product_type": constants.ProductTypeCNC,
			},
		},
		{
			name:      "SL order",
			orderType: constants.OrderTypeSL,
			requestBody: map[string]interface{}{
				"symbol":        "TCS",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeSL,
				"quantity":      "5",
				"price":         "3000.00",
				"stop_price":    "2950.00",
				"product_type": constants.ProductTypeCNC,
			},
		},
		{
			name:      "SL-M order",
			orderType: constants.OrderTypeSLM,
			requestBody: map[string]interface{}{
				"symbol":        "HDFCBANK",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeSell,
				"order_type":    constants.OrderTypeSLM,
				"quantity":      "2",
				"price":         "1500.00",
				"stop_price":    "1520.00",
				"product_type": constants.ProductTypeCNC,
			},
		},
		{
			name:      "BO order",
			orderType: constants.OrderTypeBO,
			requestBody: map[string]interface{}{
				"symbol":        "SBIN",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeBO,
				"quantity":      "1",
				"price":         "500.00",
				"stop_price":    "495.00",
				"target_price":  "520.00",
				"product_type": constants.ProductTypeCNC,
			},
		},
		{
			name:      "CO order",
			orderType: constants.OrderTypeCO,
			requestBody: map[string]interface{}{
				"symbol":        "WIPRO",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeSell,
				"order_type":    constants.OrderTypeCO,
				"quantity":      "3",
				"price":         "250.00",
				"stop_price":    "255.00",
				"target_price":  "240.00",
				"product_type": constants.ProductTypeCNC,
			},
		},
		{
			name:      "TSL order",
			orderType: constants.OrderTypeTSL,
			requestBody: map[string]interface{}{
				"symbol":          "ADANIPORTS",
				"exchange":        constants.NseCm,
				"transaction":     constants.TransactionTypeBuy,
				"order_type":      constants.OrderTypeTSL,
				"quantity":        "1",
				"price":           "800.00",
				"trail_price":     "5.00",
				"product_type":   constants.ProductTypeCNC,
			},
		},
		{
			name:      "AMO order",
			orderType: constants.OrderTypeAMO,
			requestBody: map[string]interface{}{
				"symbol":        "AXISBANK",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeAMO,
				"quantity":      "10",
				"price":         "800.00",
				"product_type": constants.ProductTypeCNC,
				"validity":      "DAY",
			},
		},
	}

	for _, tt := range tests {
		tt := tt // capture range variable
		t.Run(tt.name, func(t *testing.T) {
			// ═══════════════════════════════════════════════════════════════════
			// ACT
			// ═══════════════════════════════════════════════════════════════════
			ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", tt.requestBody)
			orders.PlaceOrderController(ctx)

			// ═══════════════════════════════════════════════════════════════════
			// ASSERT
			// ═══════════════════════════════════════════════════════════════════
			assert.Equal(t, http.StatusOK, w.Code,
				"Successful %s order must return HTTP 200", tt.orderType)

			var resp models.OrderResponse
			err := json.NewDecoder(w.Body).Decode(&resp)
			assert.NoError(t, err, "Response body must be valid JSON")
			assert.NotNil(t, resp.Data, "Response data must be present")
			assert.Equal(t, "ORD12345", resp.Data.OrderId,
				"OrderId must match mocked service response")
		})
	}
}

// TestPlaceOrderController_ValidationErrors ensures that malformed payloads are
// rejected with HTTP 400 and a clear error message. This protects the exchange
// from receiving illegal orders.
func TestPlaceOrderController_ValidationErrors(t *testing.T) {
	cleanup := resetGlobals()
	defer cleanup()

	// No need to mock OrderService because validation fails before service call.
	mockSvc := &mockOrderService{}
	orders.OrderService = mockSvc

	mockCfg := &mockConfigService{
		flags: map[string]bool{},
	}
	configs.SetConfig(mockCfg)

	tests := []struct {
		name        string
		payload     map[string]interface{}
		expectedMsg string
	}{
		{
			name: "Missing symbol",
			payload: map[string]interface{}{
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeMarket,
				"quantity":      "1",
				"price":         "0",
				"product_type": constants.ProductTypeCNC,
			},
			expectedMsg: "symbol is required",
		},
		{
			name: "Zero quantity",
			payload: map[string]interface{}{
				"symbol":        "RELIANCE",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeMarket,
				"quantity":      "0",
				"price":         "0",
				"product_type": constants.ProductTypeCNC,
			},
			expectedMsg: "quantity must be > 0",
		},
		{
			name: "Negative price for limit",
			payload: map[string]interface{}{
				"symbol":        "INFY",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeSell,
				"order_type":    constants.OrderTypeLimit,
				"quantity":      "10",
				"price":         "-1500.00",
				"product_type": constants.ProductTypeCNC,
			},
			expectedMsg: "price must be positive for limit orders",
		},
		{
			name: "Missing stop_price for SL",
			payload: map[string]interface{}{
				"symbol":        "TCS",
				"exchange":      constants.NseCm,
				"transaction":   constants.TransactionTypeBuy,
				"order_type":    constants.OrderTypeSL,
				"quantity":      "5",
				"price":         "3000.00",

// ============================================================================
// TEST HELPERS & MOCKS
// ============================================================================

// mockConfigService simulates the configuration service for feature‑flag testing.
type mockConfigService struct {
	flags map[string]bool
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
	if v, ok := m.flags[key]; ok {
		return v
	}
	return def
}

// mockCacheService simulates the session cache.
type mockCacheService struct {
	exists bool
	err    error
}

func (m *mockCacheService) CheckIfKeyExists(key string) (int, error) {
	if m.err != nil {
		return 0, m.err
	}
	if m.exists {
		return 1, nil
	}
	return 0, nil
}

// mockOrderService simulates downstream order handling.
type mockOrderService struct {
	placeResp   *models.OrderResponse
	placeErr    *constants.GenericError
	modifyResp  *models.OrderResponse
	modifyErr   *constants.GenericError
	cancelResp  *models.OrderResponse
	cancelErr   *constants.GenericError
	tslResp     *models.OrderResponse
	tslErr      *constants.GenericError
}

func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.placeResp != nil || m.placeErr != nil {
		return m.placeResp, m.placeErr
	}
	// default happy path
	return &models.OrderResponse{
		Message: "SUCCESS",
		Data:    &models.OrderResponseData{OrderID: "ORD123"},
	}, nil
}

func (m *mockOrderService) ModifyOrder(ctx *gin.Context, req *models.ModifyOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.modifyResp != nil || m.modifyErr != nil {
		return m.modifyResp, m.modifyErr
	}
	return &models.OrderResponse{
		Message: "MODIFIED",
		Data:    &models.OrderResponseData{OrderID: req.OrderID},
	}, nil
}

func (m *mockOrderService) CancelOrder(ctx *gin.Context, req *models.CancelOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.cancelResp != nil || m.cancelErr != nil {
		return m.cancelResp, m.cancelErr
	}
	return &models.OrderResponse{
		Message: "CANCELLED",
		Data:    &models.OrderResponseData{OrderID: req.OrderID},
	}, nil
}

func (m *mockOrderService) ModifyTSLOrder(ctx *gin.Context, req *models.ModifyTSLOrderReq) (*models.OrderResponse, *constants.GenericError) {
	if m.tslResp != nil || m.tslErr != nil {
		return m.tslResp, m.tslErr
	}
	return &models.OrderResponse{
		Message: "TSL_MODIFIED",
		Data:    &models.OrderResponseData{OrderID: req.OrderID},
	}, nil
}

// mockLogger captures log calls.
type mockLogger struct {
	infos []string
	warns []string
}

func (l *mockLogger) Info(msg string) {
	l.infos = append(l.infos, msg)
}
func (l *mockLogger) Warn(msg string) {
	l.warns = append(l.warns, msg)
}

// setupTestGinContext creates a Gin context with optional JSON body.
func setupTestGinContext(method, path string, body interface{}) (*gin.Context, *httptest.ResponseRecorder) {
	gin.SetMode(gin.TestMode)
	w := httptest.NewRecorder()
	ctx, _ := gin.CreateTestContext(w)

	if body != nil {
		b, _ := json.Marshal(body)
		ctx.Request = httptest.NewRequest(method, path, bytes.NewBuffer(b))
		ctx.Request.Header.Set("Content-Type", "application/json")
	} else {
		ctx.Request = httptest.NewRequest(method, path, nil)
	}

	// Default authenticated header
	ctx.Set(constants.HeaderInContext, models.ReqHeader{
		ClientID:      "TEST_CLIENT",
		Authorization: "Bearer valid-token",
		XSourceID:     "WEB",
	})

	return ctx, w
}

// ============================================================================
// TEST SUITE: placeOrderController
// ============================================================================

// TestPlaceOrderController_SuccessfulOrders_CoversAllOrderTypes validates that the
// controller accepts every supported order type when the request is well‑formed
// and the user is authenticated.
//
// BUSINESS CONTEXT:
// Each order type (MARKET, LIMIT, SL, SL‑M, BO, CO, TSL, AMO) has distinct
// validation rules. A failure to correctly route any of them could cause the
// trader's intent to be lost, leading to missed opportunities or unintended
// exposure.
//
// RISK: Incorrect handling could result in orders being sent to the wrong venue
// or with wrong parameters, causing regulatory breaches.
func TestPlaceOrderController_SuccessfulOrders_CoversAllOrderTypes(t *testing.T) {
	// Arrange
	origConfig := v5.ConfigService
	origCache := sessionCache.CacheService
	origOrderSvc := v5.OrderService

	mockCfg := &mockConfigService{flags: map[string]bool{
		"EnableBO": true,
	}}
	mockCache := &mockCacheService{exists: true}
	mockOrder := &mockOrderService{}

	// Replace globals with mocks
	v5.ConfigService = mockCfg
	sessionCache.CacheService = mockCache
	v5.OrderService = mockOrder

	defer func() {
		v5.ConfigService = origConfig
		sessionCache.CacheService = origCache
		v5.OrderService = origOrderSvc
	}()

	orderTypes := []string{
		constants.OrderTypeMarket,
		constants.OrderTypeLimit,
		constants.OrderTypeSL,
		constants.OrderTypeSLM,
		constants.OrderTypeBO,
		constants.OrderTypeCO,
		constants.OrderTypeTSL,
		constants.OrderTypeAMO,
	}

	for _, ot := range orderTypes {
		t.Run("OrderType_"+ot, func(t *testing.T) {
			req := models.AMXPlaceOrderReq{
				ExchangeSegment: constants.NseCm,
				SymbolToken:      "2885",
				TradingSymbol:    "RELIANCE",
				OrderType:        ot,
				Quantity:         "1",
				Price:            "2500.00",
				TransactionType: constants.TransactionTypeBuy,
			}
			ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

			// Act
			v5.PlaceOrderController(ctx)

			// Assert
			assert.Equal(t, http.StatusOK, w.Code,
				"Valid %s order should return 200 OK", ot)

			var resp models.OrderResponse
			err := json.NewDecoder(w.Body).Decode(&resp)
			assert.NoError(t, err, "Response body must be valid JSON")
			assert.NotNil(t, resp.Data, "Response must contain data")
			assert.NotEmpty(t, resp.Data.OrderID, "OrderID must be populated")
		})
	}
}

// TestPlaceOrderController_ValidationErrors ensures that malformed payloads are
// rejected with a 400 Bad Request. This protects the exchange from receiving
// nonsensical orders that could cause downstream failures.
//
// EDGE CASES:
// - Missing mandatory fields (e.g., SymbolToken)
// - Negative quantity
// - Zero price for LIMIT order
func TestPlaceOrderController_ValidationErrors(t *testing.T) {
	origConfig := v5.ConfigService
	origCache := sessionCache.CacheService
	origOrderSvc := v5.OrderService

	v5.ConfigService = &mockConfigService{}
	sessionCache.CacheService = &mockCacheService{exists: true}
	v5.OrderService = &mockOrderService{}

	defer func() {
		v5.ConfigService = origConfig
		sessionCache.CacheService = origCache
		v5.OrderService = origOrderSvc
	}()

	tests := []struct {
		name string
		req  models.AMXPlaceOrderReq
	}{
		{
			name: "Missing SymbolToken",
			req: models.AMXPlaceOrderReq{
				ExchangeSegment: constants.NseCm,
				TradingSymbol:    "RELIANCE",
				OrderType:        constants.OrderTypeMarket,
				Quantity:         "1",
				TransactionType: constants.TransactionTypeBuy,
			},
		},
		{
			name: "Negative Quantity",
			req: models.AMXPlaceOrderReq{
				ExchangeSegment: constants.NseCm,
				SymbolToken:      "2885",
				TradingSymbol:    "RELIANCE",
				OrderType:        constants.OrderTypeLimit,
				Quantity:         "-5",
				Price:            "2500.00",
				TransactionType: constants.TransactionTypeBuy,
			},
		},
		{
			name: "Zero Price for LIMIT",
			req: models.AMXPlaceOrderReq{
				ExchangeSegment: constants.NseCm,
				SymbolToken:      "2885",
				TradingSymbol:    "RELIANCE",
				OrderType:        constants.OrderTypeLimit,
				Quantity:         "1",
				Price:            "0",
				TransactionType: constants.TransactionTypeBuy,
			},
		},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {

// ============================================================================
// TEST HELPERS & MOCKS
// ============================================================================

// mockConfigService simulates the configuration service for feature flag testing.
type mockConfigService struct {
	flags map[string]bool
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
	if val, ok := m.flags[key]; ok {
		return val
	}
	return def
}

// mockOrderService implements the subset of the order service used by the
// controllers. All methods safely handle nil returns.
type mockOrderService struct {
	placeResp   *models.OrderResponse
	placeErr    *constants.GenericError
	modifyResp  *models.OrderResponse
	modifyErr   *constants.GenericError
	cancelResp  *models.OrderResponse
	cancelErr   *constants.GenericError
	tslResp     *models.OrderResponse
	tslErr      *constants.GenericError
	partialResp *models.OrderResponse
	partialErr  *constants.GenericError
}

func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
	return m.placeResp, m.placeErr
}
func (m *mockOrderService) ModifyOrder(ctx *gin.Context, req *models.AMXModifyOrderReq) (*models.OrderResponse, *constants.GenericError) {
	return m.modifyResp, m.modifyErr
}
func (m *mockOrderService) CancelOrder(ctx *gin.Context, req *models.AMXCancelOrderReq) (*models.OrderResponse, *constants.GenericError) {
	return m.cancelResp, m.cancelErr
}
func (m *mockOrderService) ModifyTSLOrder(ctx *gin.Context, req *models.AMXModifyTSLReq) (*models.OrderResponse, *constants.GenericError) {
	return m.tslResp, m.tslErr
}
func (m *mockOrderService) PartialPosConversion(ctx *gin.Context, req *models.PartialPosConvReq) (*models.OrderResponse, *constants.GenericError) {
	return m.partialResp, m.partialErr
}

// mockLogger captures log entries for verification.
type mockLogger struct {
	entries []string
	level   string
}

func (l *mockLogger) Info(msg string) {
	l.entries = append(l.entries, "[INFO] "+msg)
	l.level = "INFO"
}
func (l *mockLogger) Warn(msg string) {
	l.entries = append(l.entries, "[WARN] "+msg)
	l.level = "WARN"
}
func (l *mockLogger) Reset() {
	l.entries = nil
	l.level = ""
}

// setupTestGinContext creates a properly configured Gin test context.
func setupTestGinContext(method, path string, body interface{}) (*gin.Context, *httptest.ResponseRecorder) {
	gin.SetMode(gin.TestMode)
	w := httptest.NewRecorder()
	ctx, _ := gin.CreateTestContext(w)

	if body != nil {
		b, _ := json.Marshal(body)
		ctx.Request = httptest.NewRequest(method, path, bytes.NewBuffer(b))
		ctx.Request.Header.Set("Content-Type", "application/json")
	} else {
		ctx.Request = httptest.NewRequest(method, path, nil)
	}

	// Default authenticated header
	ctx.Set(constants.HeaderInContext, models.ReqHeader{
		ClientId:      "TEST_CLIENT",
		Authorization: "Bearer valid-token",
		XSourceID:     "WEB",
	})
	return ctx, w
}

// ============================================================================
// TEST SUITE: placeOrderController
// ============================================================================

// TestPlaceOrderController_HappyPath_AllOrderTypes validates that the controller
// accepts every supported order type when the request is well‑formed and the
// user is authenticated.
func TestPlaceOrderController_HappyPath_AllOrderTypes(t *testing.T) {
	// Arrange
	origService := v5.PlaceOrderService
	defer func() { v5.PlaceOrderService = origService }()

	mockSvc := &mockOrderService{
		placeResp: &models.OrderResponse{
			Message: "SUCCESS",
			Data:    &models.OrderResponseData{OrderId: "ORD123"},
		},
	}
	v5.PlaceOrderService = mockSvc

	orderTypes := []string{
		constants.OrderTypeMarket,
		constants.OrderTypeLimit,
		constants.OrderTypeSL,
		constants.OrderTypeSLM,
		constants.OrderTypeBO,
		constants.OrderTypeCO,
		constants.OrderTypeTSL,
		constants.OrderTypeAMO,
	}

	for _, ot := range orderTypes {
		t.Run("OrderType="+ot, func(t *testing.T) {
			req := models.AMXPlaceOrderReq{
				OrderType: ot,
				Symbol:    "RELIANCE",
				Quantity:  "1",
				Price:     "2500",
				Side:      constants.Buy,
			}
			ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

			// Act
			v5.PlaceOrderController(ctx)

			// Assert
			assert.Equal(t, http.StatusOK, w.Code, "valid %s order should return 200", ot)
			var resp models.OrderResponse
			err := json.NewDecoder(w.Body).Decode(&resp)
			assert.NoError(t, err, "response body must be valid JSON")
			assert.Equal(t, "SUCCESS", resp.Message)
			assert.NotEmpty(t, resp.Data.OrderId, "order id must be populated")
		})
	}
}

// TestPlaceOrderController_ValidationErrors checks that malformed requests are
// rejected with a 400 Bad Request and a descriptive error message.
func TestPlaceOrderController_ValidationErrors(t *testing.T) {
	origService := v5.PlaceOrderService
	defer func() { v5.PlaceOrderService = origService }()
	v5.PlaceOrderService = &mockOrderService{} // service should not be called

	tests := []struct {
		name       string
		payload    interface{}
		wantStatus int
		wantMsg    string
	}{
		{
			name: "MissingSymbol",
			payload: models.AMXPlaceOrderReq{
				OrderType: constants.OrderTypeMarket,
				Quantity:  "10",
				Side:      constants.Buy,
			},
			wantStatus: http.StatusBadRequest,
			wantMsg:    "symbol is required",
		},
		{
			name: "ZeroQuantity",
			payload: models.AMXPlaceOrderReq{
				Symbol:    "INFY",
				OrderType: constants.OrderTypeLimit,
				Quantity:  "0",
				Price:     "1500",
				Side:      constants.Sell,
			},
			wantStatus: http.StatusBadRequest,
			wantMsg:    "quantity must be > 0",
		},
		{
			name: "InvalidOrderType",
			payload: models.AMXPlaceOrderReq{
				Symbol:    "TCS",
				OrderType: "UNKNOWN",
				Quantity:  "5",
				Side:      constants.Buy,
			},
			wantStatus: http.StatusBadRequest,
			wantMsg:    "unsupported order type",
		},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", tt.payload)
			v5.PlaceOrderController(ctx)
			assert.Equal(t, tt.wantStatus, w.Code)
			assert.Contains(t, w.Body.String(), tt.wantMsg)
		})
	}
}

// TestPlaceOrderController_AuthFailure ensures that missing or invalid auth
// headers result in a 401 Unauthorized response.
func TestPlaceOrderController_AuthFailure(t *testing.T) {
	origService := v5.PlaceOrderService
	defer func() { v5.PlaceOrderService = origService }()
	v5.PlaceOrderService = &mockOrderService{}

	req := models.AMXPlaceOrderReq{
		Symbol:    "HDFC",
		OrderType: constants.OrderTypeMarket,
		Quantity:  "1",
		Side:      constants.Buy,
	}
	ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

	// Remove auth header to simulate failure
	ctx.Set(constants.HeaderInContext, models.ReqHeader{
		ClientId: "TEST_CLIENT",
		// Authorization omitted
		XSourceID: "WEB",
	})

	v5.PlaceOrderController(ctx)
	assert.Equal(t, http.StatusUnauthorized, w.Code)
	assert.Contains(t, w.Body.String(), "authentication required")
}

// TestPlaceOrderController_ServiceError verifies that downstream service errors
// are propagated as 502 Bad Gateway with the original error message.
func TestPlaceOrderController_ServiceError(t *testing.T) {
	origService := v5.PlaceOrderService
	defer func() { v5.PlaceOrderService = origService }()

	mockSvc := &mockOrderService{
		placeErr: &constants.GenericError{
			Code:    constants.ErrCodeServiceUnavailable,
			Message: "exchange timeout",
		},
	}
	v5.PlaceOrderService = mockSvc

	req := models.AMXPlaceOrderReq{
		Symbol:    "SBIN",
		OrderType: constants.OrderTypeMarket,
		Quantity:  "2",
		Side:      constants.Sell,
	}
	ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

	v5.PlaceOrderController(ctx)

	assert.Equal(t, http.StatusBadGateway, w.Code)
	assert.Contains(t, w.Body.String(), "exchange timeout")
}

// ============================================================================
// TEST SUITE: increaseStatusCounter
// ============================================================================

// TestIncreaseStatusCounter_BasicIncrements validates that the counter is
// incremented correctly for typical values.
func TestIncreaseStatusCounter_BasicIncrements(t *testing.T) {
	origCounter := v5.StatusCounter
	defer func() { v5.StatusCounter = origCounter }()

	// Initialise with a known value
	v5.StatusCounter = 5

	v5.IncreaseStatusCounter()
	assert.Equal(t, 6, v5.StatusCounter, "counter should increment by 1")

	v5.IncreaseStatusCounter()
	assert.Equal(t, 7, v5.StatusCounter, "subsequent increment should also work")
}

// TestIncreaseStatusCounter_ZeroAndNegative ensures that the function guards
// against underflow when the counter is zero or negative.
func TestIncreaseStatusCounter_ZeroAndNegative(t *testing.T) {
	origCounter := v5.StatusCounter
	defer func() { v5.StatusCounter = origCounter }()

	// Zero case
	v5.StatusCounter = 0
	v5.IncreaseStatusCounter()
	assert.Equal(t, 1, v5.StatusCounter, "zero counter should become 1")

	// Negative case – business rule: negative counters reset to zero before increment
	v5.StatusCounter = -3
	v5.IncreaseStatusCounter()
	assert.Equal(t, 0, v5.StatusCounter, "negative counter should be reset to zero")
}

// TestIncreaseStatusCounter_Concurrent verifies that the counter is safe under
// concurrent access (simulated with goroutines). This guards against race
// conditions in production.
func TestIncreaseStatusCounter_Concurrent(t *testing.T) {
	origCounter := v5.StatusCounter
	defer func() { v5.StatusCounter = origCounter }()

	v5.StatusCounter = 0
	done := make(chan struct{})
	const workers = 100

	for i := 0; i < workers; i++ {
		go func() {
			v5.IncreaseStatusCounter()
			done <- struct{}{}
		}()
	}
	for i := 0; i < workers; i++ {
		<-done
	}
	assert.Equal(t, workers, v5.StatusCounter, "counter must equal number of increments")
}

// ============================================================================
// TEST SUITE: increaseHitCounter
// ============================================================================

func TestIncreaseHitCounter_Basic(t *testing.T) {
	orig := v5.HitCounter
	defer func() { v5.HitCounter = orig }()

	v5.HitCounter = 10
	v5.IncreaseHitCounter()
	assert.Equal(t, 11, v5.HitCounter)
}

// TestIncreaseHitCounter_NegativeReset ensures negative values are normalized.
func TestIncreaseHitCounter_NegativeReset(t *testing.T) {
	orig := v5.HitCounter
	defer func() { v5.HitCounter = orig }()

	v5.HitCounter = -5
	v5.IncreaseHitCounter()
	assert.Equal(t, 0, v5.HitCounter, "negative hit counter should reset to zero")
}

// TestIncreaseHitCounter_ConcurrentStress tests high concurrency.
func TestIncreaseHitCounter_ConcurrentStress(t *testing.T) {
	orig := v5.HitCounter
	defer func() { v5.HitCounter = orig }()

	v5.HitCounter = 0
	const n = 200
	done := make(chan struct{})
	for i := 0; i < n; i++ {
		go func() {
			v5.IncreaseHitCounter()
			done <- struct{}{}
		}()
	}
	for i := 0; i < n; i++ {
		<-done
	}
	assert.Equal(t, n, v5.HitCounter)
}

// ============================================================================
// TEST SUITE: adminPlaceOrderController
// ============================================================================

// TestAdminPlaceOrderController_Success verifies that an admin can place any
// order type when the admin session is valid.
func TestAdminPlaceOrderController_Success(t *testing.T) {
	origSvc := v5.AdminPlaceOrderService
	origValidate := v5.ValidateAdminUserSession
	defer func() {
		v5.AdminPlaceOrderService = origSvc
		v5.ValidateAdminUserSession = origValidate
	}()

	mockSvc := &mockOrderService{
		placeResp: &models.OrderResponse{
			Message: "ADMIN_SUCCESS",
			Data:    &models.OrderResponseData{OrderId: "ADMIN123"},
		},
	}
	v5.AdminPlaceOrderService = mockSvc
	v5.ValidateAdminUserSession = func(ctx *gin.Context) (*models.AdminSession, *constants.GenericError) {
		return &models.AdminSession{UserID: "admin1"}, nil
	}

	req := models.AMXPlaceOrderReq{
		Symbol:    "YESBANK",
		OrderType: constants.OrderTypeBO,
		Quantity:  "10",
		Side:      constants.Buy,
	}
	ctx, w := setupTestGinContext(http
},
},
},
},
},
},
},
}))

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

```

---

## Summary

- **Total Prompts:** 10
- **Planner Prompts:** 1
- **Generator Prompts:** 8
- **Error Fix Prompts:** 1

---

*Generated by Auto Test Generator*