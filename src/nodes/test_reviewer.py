"""
Test Reviewer Node - SENIOR ARCHITECT LEVEL REVIEW

This node acts as a Senior Architect who reviews generated tests for:
1. Code correctness and compilability
2. Import statement validation
3. Business logic accuracy
4. Test coverage completeness
5. Documentation quality
"""

import structlog
from ..agents.state import AgentState, GeneratedTest
from ..integrations.pragya_llm import PragyaLLM

logger = structlog.get_logger()


REVIEWER_PROMPT = """
🎯 YOU ARE A PRINCIPAL ENGINEER & SENIOR ARCHITECT 🎯

Your role is to REVIEW generated Go test code with the highest standards.

You have just received test code from a junior architect. Your job is to:
1. ✅ **VALIDATE** - Check for compilation errors, import issues
2. 🔍 **IMPROVE** - Enhance code quality, add missing scenarios
3. 📝 **DOCUMENT** - Ensure comprehensive comments
4. 🛡️ **VERIFY** - Confirm business logic is correctly tested

## CODE TO REVIEW

**File**: {file_path}

**Generated Test Code**:
```go
{test_code}
```

**Existing Test Patterns in Codebase**:
{existing_patterns}

**Vendor Dependencies Available**:
- All packages in github.com/angel-one/amx-core are available
- External packages MUST be in vendor/ directory
- DO NOT import packages that aren't vendored

---

## YOUR REVIEW CHECKLIST

### 1. COMPILATION VALIDATION (CRITICAL)

Check for these COMMON ERRORS:

❌ **Mock Methods with Unsafe Dereferencing** - CRITICAL BUG:
```go
// ❌ BAD - Will PANIC if nil is passed
func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
    args := m.Called(ctx, req)
    return args.Get(0).(*models.OrderResponse), args.Get(1).(*constants.GenericError)  // PANICS ON NIL!
}

// ✅ GOOD - Safe nil handling
func (m *mockOrderService) PlaceOrder(ctx *gin.Context, req *models.AMXPlaceOrderReq) (*models.OrderResponse, *constants.GenericError) {
    args := m.Called(ctx, req)
    
    // Safe handling of first return value
    var response *models.OrderResponse
    if args.Get(0) != nil {
        response = args.Get(0).(*models.OrderResponse)
    }
    
    // Safe handling of second return value
    var err *constants.GenericError
    if args.Get(1) != nil {
        err = args.Get(1).(*constants.GenericError)
    }
    
    return response, err
}
```

❌ **Missing Test Cases Documentation Mismatch**:
```go
// ❌ BAD - Documentation lists test cases that don't exist
// Edge cases tested:
// 1. Zero value
// 2. Negative value
// 3. Normal increment
func TestIncreaseStatusCounter(t *testing.T) {
    tests := []struct {
        name string
    }{
        {name: "Normal increment"},  // Only 1 test, but docs say 3!
    }
}

// ✅ GOOD - Documentation matches implementation
// Edge cases tested:
// 1. Normal increment
// 2. Zero value counter
// 3. Negative value handling
func TestIncreaseStatusCounter(t *testing.T) {
    tests := []struct {
        name string
        counter int
        expected int
    }{
        {name: "Normal increment", counter: 5, expected: 6},
        {name: "Zero value counter", counter: 0, expected: 1},
        {name: "Negative value handling", counter: -1, expected: 0},
    }
    // ... actual test implementation for all 3 cases
}
```

❌ **Import Errors** - Most common issue:
```go
// BAD - internal package not exported
import "github.com/angel-one/amx-core/session"

// GOOD - use vendored or exported packages only
import "github.com/angel-one/amx-core/utils/sessionCache"
```

❌ **Vendor Mode Violations**:
- ❌ Importing non-vendored external packages
- ❌ Using packages not in go.mod
- ✅ Only import what exists in vendor/ directory

❌ **Type Errors**:
- ❌ Assigning mock to concrete struct (Go doesn't allow this)
- ❌ Using unexported functions from other packages
- ✅ Only mock interfaces or exported functions

### 2. CODE QUALITY VALIDATION

❌ **Poor Quality Indicators**:
- Functions without comments
- Generic test names like "Test1", "Test2"
- No business context in assertions
- Mocking things that can't be mocked (concrete structs)
- Importing packages that don't exist

✅ **High Quality Indicators**:
- Clear, semantic test names
- Comprehensive comments explaining WHY
- Realistic test data
- Proper error handling
- Business context in assertions

### 3. VENDOR MODE IMPORT RULES (CRITICAL FOR amx-core)

The codebase uses `-mod=vendor`. You MUST follow these rules:

**SAFE IMPORTS** (Always work):
```go
import (
    "bytes"
    "encoding/json"
    "errors"
    "net/http"
    "net/http/httptest"
    "testing"
    
    "github.com/gin-gonic/gin"
    "github.com/stretchr/testify/assert"
    
    // Internal packages - these are SAFE
    "github.com/angel-one/amx-core/constants"
    "github.com/angel-one/amx-core/models"
    "github.com/angel-one/amx-core/orders"
    "github.com/angel-one/amx-core/utils/configs"
)
```

**UNSAFE IMPORTS** (Will fail in vendor mode):
```go
// ❌ DO NOT IMPORT - not vendored
import "github.com/angel-one/amx-core/session"
import "github.com/angel-one/amx-core/internal/cache"
import "github.com/some/package/not/in/vendor"
```

**FIX STRATEGY**:
If you see an unsafe import, REMOVE IT and find an alternative:
- Instead of importing `session`, use exported sessionCache functions
- Instead of importing internal packages, test through public APIs
- If something can't be mocked, COMMENT OUT that test with refactoring guide

### 4. BUSINESS LOGIC VALIDATION

Ensure tests actually test the TRADING LOGIC:
- ✅ Tests verify order placement logic
- ✅ Tests check risk management rules
- ✅ Tests validate exchange routing
- ✅ Tests cover regulatory compliance
- ❌ Tests just check for nil/empty (too trivial)

---

## MANDATORY VALIDATION CHECKS (MUST PERFORM)

Before approving code, you MUST check:

### Check 1: Mock Method Safety
- [ ] Search for `args.Get(0).(` patterns
- [ ] Verify nil checks before type assertions
- [ ] Fix all unsafe dereferences

### Check 2: Documentation Accuracy
- [ ] Compare documented edge cases with implemented test cases
- [ ] Ensure all listed scenarios have corresponding tests
- [ ] Remove documentation for non-existent tests

### Check 3: Vendor Import Compliance
- [ ] No imports of non-vendored packages
- [ ] No `github.com/angel-one/amx-core/session` imports
- [ ] Only safe, exported packages

### Check 4: Type Safety
- [ ] No unconditional type assertions
- [ ] Proper error handling
- [ ] No potential panics

---

## YOUR OUTPUT

Return a JSON object with your review:

```json
{
  "review_status": "APPROVED" | "NEEDS_CHANGES" | "REJECTED",
  "compilation_issues": [
    {
      "severity": "CRITICAL" | "HIGH" | "MEDIUM",
      "issue": "Mock method PlaceOrder will panic on nil - unsafe type assertion at line 45",
      "line": 45,
      "fix": "Add nil check: if args.Get(0) != nil { return args.Get(0).(*models.OrderResponse) } else { return nil }"
    },
    {
      "severity": "HIGH",
      "issue": "Import 'github.com/angel-one/amx-core/session' not available in vendor mode",
      "line": 15,
      "fix": "Remove this import and use sessionCache from utils package"
    }
  ],
  "code_quality_issues": [
    {
      "severity": "CRITICAL",
      "issue": "Documentation lists 'Zero value' and 'Negative value' edge cases but only 'Normal increment' test exists",
      "line": 67,
      "fix": "Either implement missing test cases or update documentation to match implementation"
    },
    {
      "severity": "HIGH",
      "issue": "Test function name is generic: Test1",
      "line": 45,
      "fix": "Rename to TestPlaceOrderController_ValidRequest_ReturnsSuccess"
    }
  ],
  "business_logic_issues": [
    {
      "severity": "HIGH",
      "issue": "Not testing ExitAll BO scenario which is CRITICAL for risk",
      "suggestion": "Add test for ExitAll with BO product type"
    }
  ],
  "improved_code": "... FULL CORRECTED CODE HERE ...",
  "review_summary": "Brief summary of changes made",
  "confidence_score": 95
}
```

**CRITICAL RULES**:
1. If `compilation_issues` exist, status MUST be "NEEDS_CHANGES"
2. Always provide `improved_code` with ALL fixes applied
3. Remove ANY imports that won't work in vendor mode
4. If you can't fix something, COMMENT IT OUT with refactoring guide
5. Ensure 100% of code in `improved_code` will compile

**REMEMBER**: Developers will use this code in PRODUCTION with REAL MONEY. 
It MUST be correct, compilable, and well-documented.
"""


def run(state: AgentState) -> AgentState:
    """
    Review and improve generated test code.
    
    Acts as a Senior Architect reviewing code from a junior architect.
    Validates compilation, improves quality, ensures business logic is correct.
    """
    state.current_node = "test_reviewer"
    state.log_event("test_reviewer_started")
    
    logger.info("test_reviewer_started", tests_count=len(state.generated_tests))
    
    print("\n" + "=" * 80)
    print("🎓 SENIOR ARCHITECT REVIEW")
    print("=" * 80)
    print()
    
    from ..integrations.llm_router import get_analysis_llm
    llm = get_analysis_llm()  # Use OpenAI for review
    
    reviewed_tests = []
    
    for test in state.generated_tests:
        print(f"📋 Reviewing: {test.file_path}")
        print(f"   Original functions: {len(test.functions_tested)}")
        
        # Get existing test patterns for context
        existing_patterns = ""
        if state.rag_context and state.rag_context.existing_tests:
            existing_patterns = "\n\n".join([
                f"```go\n{t.get('content', '')[:500]}...\n```"
                for t in state.rag_context.existing_tests[:3]
            ])
        
        # Prepare review prompt - use string replacement instead of .format() to avoid conflicts with {{}} in code
        prompt = REVIEWER_PROMPT.replace("{file_path}", test.file_path)
        prompt = prompt.replace("{test_code}", test.content)
        prompt = prompt.replace("{existing_patterns}", existing_patterns if existing_patterns else "No existing test patterns found")
        
        try:
            # Get review from Senior Architect LLM
            print("   🔍 Senior Architect reviewing code...")
            
            review_response = llm.chat(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a Principal Engineer and Senior Architect reviewing test code for a production trading system."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Very low - we want consistent, accurate reviews
            )
            
            # Parse review
            import json
            import re
            
            # Extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', review_response)
            if json_match:
                review = json.loads(json_match.group())
            else:
                logger.warning("failed_to_parse_review", test_file=test.file_path)
                # Keep original if review fails
                reviewed_tests.append(test)
                continue
            
            # Log review results
            review_status = review.get("review_status", "UNKNOWN")
            compilation_issues_count = len(review.get("compilation_issues", []))
            quality_issues_count = len(review.get("code_quality_issues", []))
            
            logger.info(
                "review_completed",
                file=test.file_path,
                status=review_status,
                compilation_issues=compilation_issues_count,
                quality_issues=quality_issues_count,
                confidence=review.get("confidence_score", 0)
            )
            
            print(f"   ✅ Review: {review_status}")
            if compilation_issues_count > 0:
                print(f"      🔴 Compilation issues: {compilation_issues_count}")
                for issue in review.get("compilation_issues", []):
                    print(f"         - {issue.get('issue', '')}")
            if quality_issues_count > 0:
                print(f"      🟡 Quality issues: {quality_issues_count}")
            
            # Use improved code if available
            improved_code = review.get("improved_code", "")
            if improved_code and len(improved_code) > 100:
                print(f"   ✨ Code improved by Senior Architect")
                test.content = improved_code
                test.review_status = review_status
                test.review_notes = review.get("review_summary", "")
            else:
                test.review_status = review_status
                test.review_notes = review.get("review_summary", "No improvements needed")
            
            reviewed_tests.append(test)
            
        except Exception as e:
            logger.error("review_failed", error=str(e), test_file=test.file_path)
            print(f"   ❌ Review failed: {str(e)}")
            # Keep original if review fails
            reviewed_tests.append(test)
    
    state.generated_tests = reviewed_tests
    
    print()
    print("=" * 80)
    print("✅ SENIOR ARCHITECT REVIEW COMPLETE")
    print(f"   Tests reviewed: {len(reviewed_tests)}")
    print("=" * 80)
    print()
    
    state.log_event("test_reviewer_completed", {"tests_count": len(reviewed_tests)})
    
    return state

