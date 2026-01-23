/*
Package v5_test contains unit tests for the order controller (api/v5/order.go).
The tests cover the most important execution paths:
  * Successful order placement for a representative order type (MARKET).
  * Validation failures (missing required fields).
  * Authentication failures (missing or invalid token).
The test suite uses lightweight mocks for the OrderService, ConfigService and Logger.
All global dependencies are backed‑up and restored to avoid side‑effects between tests.
*/

package v5_test

import (
    "bytes"
    "encoding/json"
    "io"
    "net/http"
    "net/http/httptest"
    "sync"
    "testing"

    "github.com/gin-gonic/gin"
    "github.com/stretchr/testify/assert"

    v5 "github.com/angel-one/amx-core/api/v5"
    "github.com/angel-one/amx-core/constants"
    "github.com/angel-one/amx-core/models"
)

// ---------------------------------------------------------------------------
// Mocks
// ---------------------------------------------------------------------------

type mockConfigService struct {
    flags map[string]bool
    mu    sync.RWMutex
}

func (m *mockConfigService) GetBoolD(config, key string, def bool) bool {
    m.mu.RLock()
    defer m.mu.RUnlock()
    if v, ok := m.flags[key]; ok {
        return v
    }
    return def
}

type mockOrderService struct {
    placeResp *models.OrderResponse
    placeErr  *constants.GenericError
}

func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
    if m.placeResp != nil || m.placeErr != nil {
        return m.placeResp, m.placeErr
    }
    // Default happy‑path response used when the test does not need a custom one.
    return &models.OrderResponse{Message: "SUCCESS", Data: &models.OrderResponseData{OrderId: "MOCK_ORDER_001"}}, nil
}

func (m *mockOrderService) ModifyOrder(ctx *gin.Context, req *models.ModifyOrderReq) (*models.OrderResponse, *constants.GenericError) {
    return nil, nil // Not needed for the current test set.
}

func (m *mockOrderService) CancelOrder(ctx *gin.Context, req *models.CancelOrderReq) (*models.OrderResponse, *constants.GenericError) {
    return nil, nil // Not needed for the current test set.
}

type mockLogger struct {
    infos []string
    warns []string
    mu    sync.Mutex
}

func (l *mockLogger) Info(msg string) {
    l.mu.Lock()
    defer l.mu.Unlock()
    l.infos = append(l.infos, "INFO:"+msg)
}

func (l *mockLogger) Warn(msg string) {
    l.mu.Lock()
    defer l.mu.Unlock()
    l.warns = append(l.warns, "WARN:"+msg)
}

// ---------------------------------------------------------------------------
// Helper to create a Gin test context with a JSON payload.
// ---------------------------------------------------------------------------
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

    // Populate a default authenticated header – tests can override it.
    ctx.Set(constants.HeaderInContext, models.ReqHeader{ClientId: "TEST_CLIENT", Authorization: "Bearer valid_test_token", XSourceID: "WEB"})
    return ctx, w
}

// ---------------------------------------------------------------------------
// Global dependency backup/restore helpers – ensures test isolation.
// ---------------------------------------------------------------------------
type globalsBackup struct {
    orderService  v5.OrderServiceInterface
    configService v5.ConfigServiceInterface
    logger        v5.LoggerInterface
    mu            sync.Mutex
}

var backup globalsBackup

func backupGlobals() {
    backup.mu.Lock()
    backup.orderService = v5.OrderService
    backup.configService = v5.ConfigService
    backup.logger = v5.Logger
    backup.mu.Unlock()
}

func restoreGlobals() {
    backup.mu.Lock()
    v5.OrderService = backup.orderService
    v5.ConfigService = backup.configService
    v5.Logger = backup.logger
    backup.mu.Unlock()
}

// ---------------------------------------------------------------------------
// Test Cases
// ---------------------------------------------------------------------------

// TestPlaceOrderController_HappyPath verifies that a well‑formed MARKET order
// passes validation, invokes the OrderService and returns HTTP 200 with a
// populated OrderId.
func TestPlaceOrderController_HappyPath(t *testing.T) {
    backupGlobals()
    defer restoreGlobals()

    // Arrange – mock services.
    mockSvc := &mockOrderService{placeResp: &models.OrderResponse{Message: "SUCCESS", Data: &models.OrderResponseData{OrderId: "ORD123"}}}
    v5.OrderService = mockSvc
    v5.ConfigService = &mockConfigService{flags: map[string]bool{}}
    v5.Logger = &mockLogger{}

    req := models.AMXPlaceOrderReq{
        TradingSymbol:   "RELIANCE",
        SymbolToken:     "2885",
        ExchangeSegment: constants.NseCm,
        TransactionType: constants.TransactionTypeBuy,
        OrderType:       constants.OrderTypeMarket,
        Quantity:        "1",
        ProductType:     constants.ProductTypeCNC,
    }
    ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

    // Act
    v5.PlaceOrderController(ctx)

    // Assert
    assert.Equal(t, http.StatusOK, w.Code, "valid market order should return 200")
    var resp models.OrderResponse
    err := json.NewDecoder(w.Body).Decode(&resp)
    assert.NoError(t, err, "response must be valid JSON")
    assert.Equal(t, "ORD123", resp.Data.OrderId, "order id must be propagated from service")
}

// TestPlaceOrderController_ValidationError ensures the controller returns 400
// when required fields are missing.
func TestPlaceOrderController_ValidationError(t *testing.T) {
    backupGlobals()
    defer restoreGlobals()

    v5.OrderService = &mockOrderService{}
    v5.ConfigService = &mockConfigService{flags: map[string]bool{}}
    v5.Logger = &mockLogger{}

    // Missing TradingSymbol – a required field.
    req := models.AMXPlaceOrderReq{
        SymbolToken:     "2885",
        ExchangeSegment: constants.NseCm,
        TransactionType: constants.TransactionTypeBuy,
        OrderType:       constants.OrderTypeMarket,
        Quantity:        "1",
        ProductType:     constants.ProductTypeCNC,
    }
    ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

    v5.PlaceOrderController(ctx)

    assert.Equal(t, http.StatusBadRequest, w.Code, "missing trading_symbol should yield 400")
    body, _ := io.ReadAll(w.Body)
    assert.Contains(t, string(body), "trading_symbol is required", "error message must mention missing trading_symbol")
}

// TestPlaceOrderController_AuthFailure verifies that a request without a valid
// Authorization header is rejected with HTTP 401.
func TestPlaceOrderController_AuthFailure(t *testing.T) {
    backupGlobals()
    defer restoreGlobals()

    v5.OrderService = &mockOrderService{}
    v5.ConfigService = &mockConfigService{flags: map[string]bool{}}
    v5.Logger = &mockLogger{}

    req := models.AMXPlaceOrderReq{
        TradingSymbol:   "RELIANCE",
        SymbolToken:     "2885",
        ExchangeSegment: constants.NseCm,
        TransactionType: constants.TransactionTypeBuy,
        OrderType:       constants.OrderTypeMarket,
        Quantity:        "1",
        ProductType:     constants.ProductTypeCNC,
    }
    ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

    // Simulate missing token by overwriting the header stored in the context.
    ctx.Set(constants.HeaderInContext, models.ReqHeader{ClientId: "TEST_CLIENT", XSourceID: "WEB"})

    v5.PlaceOrderController(ctx)

    assert.Equal(t, http.StatusUnauthorized, w.Code, "missing auth token must return 401")
    body, _ := io.ReadAll(w.Body)
    assert.Contains(t, string(body), "authorization header missing", "error should mention missing auth header")
}

// ---------------------------------------------------------------------------
// Additional example: feature‑flag driven ExitAll BO test (illustrative).
// ---------------------------------------------------------------------------
func TestPlaceOrderController_ExitAllBOFeatureFlag(t *testing.T) {
    backupGlobals()
    defer restoreGlobals()

    mockSvc := &mockOrderService{placeResp: &models.OrderResponse{Message: "EXIT_ALL_SUCCESS", Data: &models.OrderResponseData{OrderId: "EXIT123"}}}
    v5.OrderService = mockSvc
    v5.ConfigService = &mockConfigService{flags: map[string]bool{"EnableExitAllBO": true}}
    v5.Logger = &mockLogger{}

    req := models.AMXPlaceOrderReq{
        TradingSymbol:   "RELIANCE",
        SymbolToken:     "2885",
        ExchangeSegment: constants.NseCm,
        TransactionType: constants.TransactionTypeBuy,
        OrderType:       constants.OrderTypeBO,
        Quantity:        "1",
        Price:           "2500",
        StopLoss:        "2450",
        Target:          "2600",
        ProductType:     constants.ProductTypeCNC,
    }
    ctx, w := setupTestGinContext(http.MethodPost, "/v5/placeOrder", req)

    v5.PlaceOrderController(ctx)

    assert.Equal(t, http.StatusOK, w.Code, "BO order with ExitAll flag enabled should succeed")
    var resp models.OrderResponse
    _ = json.NewDecoder(w.Body).Decode(&resp)
    assert.Equal(t, "EXIT_ALL_SUCCESS", resp.Message)
}
