# Additional Prompt Feature

## Overview

Users can now provide custom instructions to the LLM via the `additional_prompt` field in the API request. The LLM will intelligently evaluate the prompt and incorporate it if it makes sense, or discard it if it doesn't add value.

## API Changes

### New Field: `additional_prompt`

**Type:** `string` (optional)  
**Description:** Additional instructions for the LLM to customize test generation

## Example Curl Commands

### 1. Basic Request (No Additional Prompt)
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master"
  }'
```

### 2. With Focus on Edge Cases
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Focus heavily on edge cases and boundary conditions. Test with extreme values and unusual input combinations."
  }'
```

### 3. With Performance Testing Focus
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Add performance and concurrency tests. Test how the function behaves under high load and concurrent access."
  }'
```

### 4. With Security Focus
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Focus on security testing. Test for SQL injection, XSS, authentication bypass, and authorization issues."
  }'
```

### 5. With Business Logic Focus
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Emphasize testing all business logic branches, especially TSL (Trailing Stop Loss) and BO (Bracket Order) scenarios. Test order state transitions thoroughly."
  }'
```

### 6. With Specific Test Types
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Generate integration tests that test the full flow from HTTP request to database. Mock only external services like exchanges."
  }'
```

### 7. Nonsensical Prompt (Will Be Ignored)
```bash
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Make the tests sing and dance while juggling bananas"
  }'
```
*The LLM will recognize this doesn't make sense and ignore it.*

## How It Works

1. **User provides custom instructions** via `additional_prompt` field
2. **LLM receives the prompt** along with the standard test generation instructions
3. **LLM evaluates the prompt**:
   - If it's relevant and helpful → Incorporates it into test generation
   - If it's nonsensical or irrelevant → Ignores it
4. **Tests are generated** with or without the additional context

## Good Prompt Examples

✅ **Specific and Actionable:**
- "Focus on testing error handling paths"
- "Add tests for concurrent access scenarios"
- "Test all validation rules thoroughly"
- "Include tests for rate limiting behavior"

✅ **Domain-Specific:**
- "Test all trading order types: BO, CO, TSL, AMO"
- "Verify margin calculations are correct"
- "Test position squaring logic"

✅ **Quality-Focused:**
- "Ensure 100% branch coverage"
- "Add negative test cases for each validation"
- "Test with realistic production data"

## Bad Prompt Examples

❌ **Too Vague:**
- "Make it better"
- "Add more tests"
- "Test everything"

❌ **Nonsensical:**
- "Use quantum computing for tests"
- "Make tests in Klingon"
- "Test with unicorns"

❌ **Contradictory:**
- "Don't test anything but test everything"
- "Skip all edge cases but cover all scenarios"

## Implementation Details

### Files Modified:
1. `src/main.py` - Added `additional_prompt` field to request model
2. `src/agents/state.py` - Added `additional_prompt` to AgentState
3. `src/worker.py` - Pass `additional_prompt` through workflow
4. `src/agents/graph.py` - Accept and use `additional_prompt` in direct workflow
5. `src/nodes/test_planner.py` - (Will use prompt in planning)
6. `src/nodes/test_generator.py` - (Will use prompt in generation)

### Where the Prompt is Used:
- **Test Planning**: LLM considers the prompt when creating the test plan
- **Test Generation**: LLM incorporates the instructions when writing tests
- **Test Review**: Senior Architect considers the prompt during review

## Testing the Feature

```bash
# 1. Restart the server (if needed)
pkill -f "uvicorn src.main:app"
cd /Users/Yash.Goyal/auto-test-generator
source venv/bin/activate
python -m uvicorn src.main:app --host 0.0.0.0 --port 8080 --log-level info

# 2. Submit a request with custom prompt
curl -X POST 'http://localhost:8080/api/generate-tests-direct' \
  --header 'Content-Type: application/json' \
  --data '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master",
    "additional_prompt": "Focus on testing TSL (Trailing Stop Loss) edge cases and BO (Bracket Order) workflows. Test order state transitions."
  }'

# 3. Check the logs to see how the prompt is used
# 4. Check the generated PR to see if the tests reflect the custom instructions
```

## Benefits

1. **Customization**: Users can guide test generation based on their needs
2. **Flexibility**: Different test focuses for different scenarios
3. **Intelligence**: LLM filters out nonsensical prompts automatically
4. **No Breaking Changes**: Field is optional, existing requests work unchanged
