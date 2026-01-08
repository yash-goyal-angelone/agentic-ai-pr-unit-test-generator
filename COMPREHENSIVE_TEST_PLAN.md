# Comprehensive Unit Test Plan for placeOrderController (v5)

## Goal
Achieve 70-80% unit test coverage for placeOrderController and all its downstream dependencies.

## Analysis Summary

### placeOrderController Complexity
- **Total Lines**: 501 lines
- **Conditional Branches**: 36+
- **Downstream Functions Called**: 33 different functions
- **Business Flows**: 7 major flows

---

## Test Generation Strategy

### Phase 1: Helper Functions (Priority: HIGH)
**Location**: `api/v5/order.go`

These are simpler, isolated functions - test first for quick wins:

1. ✅ `FetchAndHandleSymbolDetails` - Symbol lookup and error handling
2. ✅ `FetchSymbolDetails` - Symbol fetching logic
3. `increaseStatusCounter` - Metrics counter
4. `increaseHitCounter` - Metrics counter  
5. `infoTransFileLoggerOrder` - Logger helper
6. `warnTransFileLoggerOrder` - Logger helper
7. `transactionalLoggerHelperOrder` - Logger helper

**Expected Tests**: 15-20 test functions
**Coverage Impact**: +30% for helper functions

---

### Phase 2: Request Validation & Mappers (Priority: HIGH)
**Location**: `models/` package

Test the data transformation layer:

#### Request Validators
1. `request.Validate()` - Main validation
2. `request.ValidateExitAllPositions()` - ExitAll validation
3. `request.TrailInfo.ValidateV5()` - TSL validation
4. `request.ValidateSetExitFields()` - SetExit validation

#### Mappers
5. `models.PlaceOrderMapperV5()` - Request to internal model
6. `models.PlaceAMOOrderV5Mapper()` - AMO order mapping
7. `models.TrailInfoMapperV5()` - TSL info mapping
8. `models.SetExitMapperV5()` - SetExit mapping
9. `models.MapResponseDataToCompliantResponseDataV5()` - Response mapping

**Expected Tests**: 25-30 test functions
**Coverage Impact**: +20% for mappers/validators

---

### Phase 3: Business Logic Flows (Priority: CRITICAL)
**Test Complex Conditional Branches**

#### 3.1 ExitAllPositions Flow
Test Cases:
- Feature flag enabled + BO product
- Feature flag enabled + CO product
- Feature flag disabled (error case)
- Validation errors
- `orders.ExitAllBOCO()` success/failure

**Functions to Test**:
- `orders.ExitAllBOCO()`
- `models.PlaceOrderMapperV5()` (with exitAll context)

**Expected Tests**: 5-6 test functions

#### 3.2 TSL (Trailing Stop Loss) Flow  
Test Cases:
- TSL flow enabled + valid TSL order
- TSL flow disabled
- TSL validation errors
- `models.ConfigureTSLAlgoData()` execution
- `orders.PlaceTSLSupportOrder()` call

**Functions to Test**:
- `models.IsTSLPlaceOrderV5()`
- `validator.IsScheduleTSLPlaceOrderV5()`
- `models.ConfigureTSLAlgoData()`
- `orders.PlaceTSLSupportOrder()`

**Expected Tests**: 6-7 test functions

#### 3.3 SetExit Flow
Test Cases:
- SetExit flow enabled
- SetExit flow disabled (error)
- Validation errors
- Multi-order path
- Single condition path

**Functions to Test**:
- `models.IsSetExitOrder()`
- `validator.IsScheduleSetExitPlaceOrderV5()`
- `orders.CreateSetExitCondition()`

**Expected Tests**: 5-6 test functions

#### 3.4 AMO Routing Flow
Test Cases:
- Segment fetch errors
- Timing fetch errors
- T0 order validation
- AMO flow redirect = true
- AMO flow redirect = false
- TPIN validation

**Functions to Test**:
- `orders.FetchAmoSegmentForPlaceOrderV5()`
- `scrip_insights_helper.FetchSegmentTimingsFromStore()`
- `orders.IsT0OrderBetweenNormalAndAmoWindow()`
- `orders.IsAMOFlow()`
- `orders.IsAMOFlowForTPINValidation()`
- `orders.PlaceAMOOrderV3()`

**Expected Tests**: 8-10 test functions

#### 3.5 PCA (Pre-Call Auction) Flow
Test Cases:
- PCA enabled + exchange in list
- PCA disabled
- Schedule order handling
- Redirect errors

**Functions to Test**:
- `configs.IsPCAEnabled()`
- `configs.GetPCAExchange()`
- `orders.CheckRedirectToAlwaysOnForPCA()`

**Expected Tests**: 4-5 test functions

#### 3.6 Market Protection Price
Test Cases:
- MPP enabled
- MPP disabled  
- Check and disable logic

**Functions to Test**:
- `orders.CheckAndDisableMpp()`

**Expected Tests**: 2-3 test functions

#### 3.7 Order Placement Switch
Test Cases:
- Redirect to AlwaysOn path
- SetExit order path
- TSL order path
- Default order path

**Functions to Test**:
- `orders.PlaceAMOOrderV3()`
- `orders.CreateSetExitCondition()`
- `orders.PlaceTSLSupportOrder()`
- `orders.GetService().PlaceOrderV3()`

**Expected Tests**: 4 test functions

**Phase 3 Total**: 35-40 test functions

---

### Phase 4: placeOrderController Integration (Priority: MEDIUM)
**Complete end-to-end scenarios**

Test Cases:
1. ✅ Session authentication (DONE)
2. ✅ Request binding errors (DONE)
3. ✅ Request validation errors (DONE)
4. ✅ GuiOrderId handling (DONE)
5. ✅ Metrics counters (DONE)
6. Symbol details fetch errors
7. Complete success path for each flow

**Expected Tests**: 10-12 test functions (6 already done)

---

## Execution Plan

### Batch 1: Quick Wins (Helper Functions)
```bash
# Generate tests for simple helpers
for func in increaseStatusCounter increaseHitCounter infoTransFileLoggerOrder warnTransFileLoggerOrder transactionalLoggerHelperOrder; do
  python scripts/generate_direct_tests.py \
    --file=/Users/Yash.Goyal/amx-core/api/v5/order.go \
    --function=$func \
    --repo-path=/Users/Yash.Goyal/amx-core
done
```

### Batch 2: Symbol Handling
```bash
python scripts/generate_direct_tests.py \
  --file=/Users/Yash.Goyal/amx-core/api/v5/order.go \
  --function=FetchAndHandleSymbolDetails \
  --function=FetchSymbolDetails \
  --repo-path=/Users/Yash.Goyal/amx-core
```

### Batch 3: Validators (in models package)
Test request validation methods separately by creating focused test scenarios.

### Batch 4: Business Flows
Generate comprehensive tests for each flow (ExitAll, TSL, SetExit, AMO, PCA).

### Batch 5: Controller Integration
Add missing controller-level tests for complete coverage.

---

## Success Metrics

### Coverage Goals
| Component | Current | Target | Tests Needed |
|-----------|---------|--------|--------------|
| Helper Functions | 0% | 80% | 15-20 |
| Validators/Mappers | 0% | 70% | 25-30 |
| Business Flows | 0% | 70% | 35-40 |
| placeOrderController | 25% | 75% | +10-15 |
| **TOTAL** | **~10%** | **70-75%** | **85-105 tests** |

### Quality Metrics
- ✅ All tests must compile on first try
- ✅ Each test must test actual business logic (not just "no error")
- ✅ Proper mocking of all dependencies
- ✅ Table-driven test structure
- ✅ Focus on conditional branches

---

## File Organization

```
api/v5/
├── orders_test.go (existing - 12 tests)
├── aiGeneratedUnitTests_order_test.go (new - 6 tests, PR #2076)
├── aiGeneratedUnitTests_order_helpers_test.go (new - Phase 1)
├── aiGeneratedUnitTests_order_flows_test.go (new - Phase 3)
└── aiGeneratedUnitTests_order_integration_test.go (new - Phase 4)
```

---

## Timeline

- **Phase 1 (Helpers)**: 15-20 minutes
- **Phase 2 (Validators)**: 30-40 minutes
- **Phase 3 (Business Flows)**: 60-90 minutes
- **Phase 4 (Integration)**: 20-30 minutes

**Total Time**: 2-3 hours for complete generation

---

## Next Steps

1. Execute Batch 1 (helpers) ✓
2. Execute Batch 2 (symbol handling) ✓
3. Create focused prompts for business flows
4. Generate and validate all tests
5. Create comprehensive PR(s)
6. Measure final coverage with `go test -cover`

