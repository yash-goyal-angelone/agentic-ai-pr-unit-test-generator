# Direct Test Generation Flow - Complete Technical Walkthrough

This document provides a detailed step-by-step explanation of what happens when you use the `/api/generate-tests-direct` endpoint to generate comprehensive unit tests for a Go controller.

---

## 📋 Example Request

```bash
curl -X POST http://localhost:8080/api/generate-tests-direct \
  -H "Content-Type: application/json" \
  -d '{
    "source_file": "api/v5/order.go",
    "target_function": "placeOrderController",
    "comprehensive": true,
    "base_branch": "master"
  }'
```

**Response:**
```json
{
  "request_id": "a1b2c3d4",
  "status": "queued",
  "message": "Direct test generation queued for api/v5/order.go. Position in queue: 1. Check status at /api/status/a1b2c3d4"
}
```

---

## 🔄 Complete Flow - Step by Step

### **Phase 1: API Request Handling**

#### **Step 1: FastAPI Receives Request** (`src/main.py`)

**What happens:**
- FastAPI endpoint `/api/generate-tests-direct` receives the POST request
- Pydantic validates the request body against `DirectTestGenerationRequest` model
- Extracts parameters:
  - `source_file`: "api/v5/order.go"
  - `target_function`: "placeOrderController"
  - `comprehensive`: true
  - `base_branch`: "master" (default if not specified)

**Code Location:** `src/main.py:259-304`

**Output:** Validated request object

---

#### **Step 2: Submit to Worker Queue** (`src/worker.py`)

**What happens:**
- Calls `worker_queue.submit_direct_request()` with all parameters
- Creates a `TestGenerationRequest` object with:
  - Unique `request_id` (8-char UUID)
  - `direct_mode=True`
  - All request parameters including `base_branch`
  - Status: `QUEUED`
- Adds request to async queue for sequential processing
- Stores request in `active_requests` dictionary for status tracking

**Code Location:** `src/worker.py:153-199`

**Output:** Request ID returned to user

**Why Sequential?** The worker processes one request at a time to avoid Git conflicts when working with the same repository.

---

### **Phase 2: Background Processing**

#### **Step 3: Worker Picks Up Request** (`src/worker.py`)

**What happens:**
- Background worker loop (`_worker_loop`) continuously monitors the queue
- Picks up the next request from the queue
- Updates request status to `IN_PROGRESS`
- Records `started_at` timestamp

**Code Location:** `src/worker.py:235-257`

---

#### **Step 4: Execute Direct Workflow** (`src/agents/graph.py`)

**What happens:**
- Worker calls `run_direct_workflow()` with all parameters
- Reads the source file from disk: `/path/to/amx-core/api/v5/order.go`
- Extracts all function names from the source file using regex
- If `comprehensive=true`: Tests ALL functions in the file
- If `target_function` specified: Tests only that function
- Creates synthetic `CodeChange` and `PRInfo` objects (mimicking PR mode)
- Initializes `AgentState` with:
  - `direct_mode=True`
  - `direct_source_file="api/v5/order.go"`
  - `direct_target_functions=["placeOrderController", ...]`
  - `base_branch="master"` ← **Your specified branch**
  - Synthetic PR info

**Code Location:** `src/agents/graph.py:266-438`

**Output:** Initialized `AgentState` ready for the workflow

---

### **Phase 3: LangGraph Workflow Execution**

The workflow is a state machine that passes `AgentState` through multiple nodes:

---

#### **Step 5: RAG Context Resolver** (`src/nodes/rag_context_resolver.py`)

**What happens:**
- Queries ChromaDB vector database for similar code
- Searches for:
  - Existing tests for similar functions
  - Mock patterns used in the codebase
  - Related code implementations
- Uses embeddings to find semantically similar code
- Adds context to `state.rag_context`

**Code Location:** `src/nodes/rag_context_resolver.py`

**Output:** `AgentState` with RAG context populated

**Why?** This ensures generated tests follow existing patterns and conventions in your codebase.

---

#### **Step 6: Test Planner** (`src/nodes/test_planner.py`)

**What happens:**
- Analyzes the source code and RAG context
- Calls Pragya LLM with a detailed prompt containing:
  - Source code of all target functions
  - Existing test patterns from RAG
  - Business logic analysis
- LLM creates a structured test plan with:
  - Functions to test
  - Test scenarios (happy path, edge cases, error cases)
  - Priority ordering
  - Skip reasons (if function can't be tested)
- Parses LLM response into `TestPlan` object

**Code Location:** `src/nodes/test_planner.py`

**Output:** `AgentState` with `test_plan` populated

**Example Test Plan:**
```
- placeOrderController
  - Happy path: Valid order placement
  - Edge case: Nil request
  - Error case: Invalid symbol
  - Error case: Validation failure
```

---

#### **Step 7: Go Module Setup** (`src/nodes/go_module_setup.py`)

**What happens:**
- Runs `go mod tidy` to ensure dependencies are up to date
- Runs `go mod download` to fetch any missing packages
- Ensures the Go environment is ready for test compilation

**Code Location:** `src/nodes/go_module_setup.py`

**Output:** Clean Go module state

---

#### **Step 8: Test Generator** (`src/nodes/test_generator.py`)

**What happens:**
- For each item in the test plan:
  - Builds context for LLM (source code, RAG examples, test plan)
  - Calls Pragya LLM to generate Go test code
  - LLM generates table-driven tests following Go best practices
  - Extracts Go code from LLM response (removes markdown fences)
  - Applies extensive post-processing:
    - Fixes common typos
    - Fixes import errors
    - Removes self-imports (import cycles)
    - Fixes trailing commas in structs
    - Adds missing imports
    - Removes unused imports
    - Validates code structure
- Creates test file path: `api/v5/aiGeneratedUnitTests_order_test.go`
- Stores in `state.generated_tests`

**Code Location:** `src/nodes/test_generator.py`

**Output:** `AgentState` with `generated_tests` populated

**File Naming:** Uses `aiGeneratedUnitTests_` prefix to avoid overwriting existing tests

---

#### **Step 9: Test Reviewer** (`src/nodes/test_reviewer.py`)

**What happens:**
- Reviews generated tests for quality
- Checks for common issues
- Adds review notes to each test
- Marks tests as APPROVED, NEEDS_CHANGES, or REJECTED

**Code Location:** `src/nodes/test_reviewer.py`

**Output:** `AgentState` with reviewed tests

---

#### **Step 10: Test Executor** (`src/nodes/test_executor.py`)

**What happens:**
- Writes all generated test files to disk
- Runs `go test -v ./api/v5/...` with timeout
- Parses test output to extract:
  - Compilation errors
  - Test failures
  - Panic traces
  - Pass/fail counts
- Updates `state.last_test_result`

**Code Location:** `src/nodes/test_executor.py`

**Output:** `AgentState` with test execution results

**Possible Outcomes:**
- ✅ **All tests pass** → Go to Step 11
- ❌ **Tests fail & retry_count < 3** → Go to Error Resolver (Step 10a)
- ❌ **Tests fail & retry_count >= 3** → Go to Failure Handler

---

#### **Step 10a: Error Resolver** (If tests fail) (`src/nodes/error_resolver.py`)

**What happens:**
- Parses error messages from test output
- Calls Pragya LLM with:
  - Failed test code
  - Error messages
  - Compilation errors
- LLM fixes the issues
- Increments `retry_count`
- Returns to Test Generator (Step 8) to regenerate tests

**Code Location:** `src/nodes/error_resolver.py`

**Max Retries:** 3 attempts

**Output:** Fixed test code, back to Test Generator

---

#### **Step 11: Git Operator** (`src/nodes/git_operator.py`)

**What happens:**
- **Checks out base branch:** `git checkout master` (or your specified `base_branch`)
- **Pulls latest changes:** `git pull origin master`
- **Creates new branch:** `git checkout -b auto-tests/order-controller-abc123`
- **Commits test files:** `git add` + `git commit -m "test: Add unit tests for placeOrderController"`
- **Pushes to GitHub:** `git push origin auto-tests/order-controller-abc123`
- Updates `state.git_operation` with branch details

**Code Location:** `src/nodes/git_operator.py`

**Branch Naming:** `auto-tests/{source-file-name}-{timestamp}`

**Output:** `AgentState` with git operation details

---

#### **Step 12: PR Creator** (`src/nodes/pr_creator.py`)

**What happens:**
- Generates PR title: `"test: Add unit tests for PR #0 (placeOrderController)"`
- Generates detailed PR description with:
  - Files tested table
  - Test coverage statistics
  - Edge cases covered
  - How to run tests
- **Checks for existing PRs** from the same branch
- **Closes old PRs** if found (to avoid duplicates)
- **Creates new PR** via GitHub API:
  - `head`: `auto-tests/order-controller-abc123`
  - `base`: `master` ← **Your specified base_branch**
  - Title and description
- Updates `state.created_pr` with PR details

**Code Location:** `src/nodes/pr_creator.py:99-268`

**Output:** `AgentState` with created PR URL

---

#### **Step 13: Test Report Poster** (`src/nodes/test_report_poster.py`)

**What happens:**
- Generates comprehensive test report markdown
- Posts as a comment on the created PR with:
  - ✅ Test results summary (passed/failed/total)
  - 📊 Pass rate percentage
  - 📝 Files generated
  - 📋 Coverage details
  - 🚀 How to run the tests
- Marks workflow as complete

**Code Location:** `src/nodes/test_report_poster.py`

**Output:** Final `AgentState` with status SUCCESS

---

### **Phase 4: Response to User**

#### **Step 14: Worker Completes** (`src/worker.py`)

**What happens:**
- Worker updates request status to `COMPLETED`
- Records `completed_at` timestamp
- Stores final result in `active_requests[request_id]`
- Result includes:
  - Status: "success"
  - Created PR URL
  - Created PR number

**Code Location:** `src/worker.py:259-357`

---

#### **Step 15: User Checks Status**

**Request:**
```bash
curl http://localhost:8080/api/status/a1b2c3d4
```

**Response:**
```json
{
  "request_id": "a1b2c3d4",
  "status": "completed",
  "pr_url": "",
  "created_at": "2026-01-08T05:47:00Z",
  "started_at": "2026-01-08T05:47:05Z",
  "completed_at": "2026-01-08T05:50:30Z",
  "queue_position": null,
  "result": {
    "status": "success",
    "message": "Completed",
    "created_pr_url": "https://github.com/angel-one/amx-core/pull/2077",
    "created_pr_number": 2077
  }
}
```

---

## 🎯 Key Features

### **1. Base Branch Configuration**
- You can now specify which branch to target for the PR
- Default: `"master"`
- Example: `"base_branch": "develop"` or `"base_branch": "release/v2.0"`
- The system will:
  - Checkout and pull from that branch
  - Create a new branch from it
  - Raise the PR against it

### **2. Sequential Processing**
- Worker queue processes one request at a time
- Prevents Git conflicts
- Each request gets full repository access

### **3. Automatic Error Recovery**
- Up to 3 retry attempts
- LLM fixes compilation errors and test failures
- Extensive post-processing to fix common mistakes

### **4. RAG-Powered Generation**
- Uses existing test patterns from your codebase
- Ensures consistency with your coding standards
- Generates idiomatic Go tests

---

## 📊 Visual Flow Diagram

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'darkMode': true }}}%%

flowchart TD
    Start([User sends curl request]) --> API[FastAPI Endpoint<br/>/api/generate-tests-direct]
    API --> Validate[Validate Request<br/>DirectTestGenerationRequest]
    Validate --> Queue[Submit to Worker Queue<br/>request_id generated]
    Queue --> Response[Return request_id to user]
    
    Queue --> Worker[Background Worker<br/>Picks up request]
    Worker --> DirectFlow[run_direct_workflow<br/>Read source file<br/>Extract functions]
    DirectFlow --> InitState[Initialize AgentState<br/>direct_mode=True<br/>base_branch=master]
    
    InitState --> RAG[RAG Context Resolver<br/>Query ChromaDB<br/>Find similar code/tests]
    RAG --> Planner[Test Planner<br/>LLM creates test plan<br/>Identifies scenarios]
    Planner --> GoSetup[Go Module Setup<br/>go mod tidy<br/>go mod download]
    GoSetup --> Generator[Test Generator<br/>LLM generates Go tests<br/>Post-processing fixes]
    Generator --> Reviewer[Test Reviewer<br/>Quality check<br/>Review notes]
    Reviewer --> Executor[Test Executor<br/>Write files to disk<br/>Run go test -v]
    
    Executor --> CheckPass{Tests Pass?}
    CheckPass -->|Yes| GitOp[Git Operator<br/>Checkout base_branch<br/>Pull latest<br/>Create new branch<br/>Commit & Push]
    CheckPass -->|No & retry < 3| ErrorResolver[Error Resolver<br/>LLM fixes errors<br/>Increment retry_count]
    ErrorResolver --> Generator
    CheckPass -->|No & retry >= 3| Failure[Failure Handler<br/>Partial success or fail]
    
    GitOp --> PRCreate[PR Creator<br/>Generate title/description<br/>Create PR to base_branch<br/>Close old PRs]
    Failure --> GitOp
    
    PRCreate --> Report[Test Report Poster<br/>Post comment on PR<br/>Test statistics]
    Report --> Complete[Worker marks COMPLETED<br/>Store result]
    Complete --> UserCheck([User checks /api/status<br/>Gets PR URL])
    
    style Start fill:#1a1a1a,stroke:#fff,color:#fff
    style API fill:#2d4a7c,stroke:#fff,color:#fff
    style Queue fill:#2d4a7c,stroke:#fff,color:#fff
    style Worker fill:#2d4a7c,stroke:#fff,color:#fff
    style RAG fill:#3d5a8c,stroke:#fff,color:#fff
    style Planner fill:#3d5a8c,stroke:#fff,color:#fff
    style Generator fill:#3d5a8c,stroke:#fff,color:#fff
    style Executor fill:#3d5a8c,stroke:#fff,color:#fff
    style GitOp fill:#2d6a4c,stroke:#fff,color:#fff
    style PRCreate fill:#2d6a4c,stroke:#fff,color:#fff
    style Report fill:#2d6a4c,stroke:#fff,color:#fff
    style Complete fill:#2d6a4c,stroke:#fff,color:#fff
    style ErrorResolver fill:#8c3d3d,stroke:#fff,color:#fff
    style Failure fill:#8c3d3d,stroke:#fff,color:#fff
    style UserCheck fill:#1a1a1a,stroke:#fff,color:#fff
```

---

## ⏱️ Typical Timeline

| Phase | Duration | Description |
|-------|----------|-------------|
| API Request | < 1s | Request validation and queuing |
| RAG Context | 5-10s | Vector search in ChromaDB |
| Test Planning | 30-60s | LLM analyzes code and creates plan |
| Test Generation | 60-120s | LLM generates test code |
| Test Execution | 10-30s | Compile and run tests |
| Error Resolution | 30-60s per retry | If tests fail (up to 3 retries) |
| Git Operations | 5-10s | Branch creation, commit, push |
| PR Creation | 2-5s | GitHub API calls |
| **Total** | **2-5 minutes** | For comprehensive controller testing |

---

## 🔍 Example: placeOrderController

For a complex controller like `placeOrderController` (501 lines, 36+ branches):

**Input:**
```json
{
  "source_file": "api/v5/order.go",
  "target_function": "placeOrderController",
  "comprehensive": true,
  "base_branch": "master"
}
```

**What Gets Generated:**
- File: `api/v5/aiGeneratedUnitTests_order_test.go`
- Tests for:
  - placeOrderController (main function)
  - FetchAndHandleSymbolDetails
  - FetchSymbolDetails
  - increaseStatusCounter
  - increaseHitCounter
  - Helper functions
- Test scenarios:
  - Happy path
  - Session validation errors
  - Request binding errors
  - Symbol fetch errors
  - Each conditional branch
  - Error propagation
- Total: 15-25 test functions
- Coverage: 70-80% of the controller

**PR Created:**
- Branch: `auto-tests/order-controller-20260108`
- Target: `master` (your specified base_branch)
- Title: `test: Add unit tests for PR #0 (placeOrderController, FetchSymbolDetails, ...)`
- Comment: Detailed test report with statistics

---

## 🛠️ Configuration Options

### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `source_file` | string | ✅ Yes | - | Path to Go file (e.g., "api/v5/order.go") |
| `target_function` | string | ❌ No | null | Specific function to test (null = all functions) |
| `comprehensive` | boolean | ❌ No | true | Generate tests for all functions in file |
| `repo_path` | string | ❌ No | config | Path to repository (uses config if not provided) |
| `base_branch` | string | ❌ No | "master" | Branch to create PR against |

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `REPO_PATH` | Local path to Go repository | Required |
| `PRAGYA_LLM_BASE_URL` | Pragya LLM API endpoint | Required |
| `MAX_ERROR_RETRIES` | Max retry attempts | 3 |
| `TEST_EXECUTION_TIMEOUT` | Test timeout (seconds) | 120 |

---

## 📝 Summary

The direct test generation flow:

1. **Receives** your request with source file and optional target function
2. **Queues** it for sequential processing
3. **Analyzes** the code using RAG to find similar patterns
4. **Plans** comprehensive test scenarios using LLM
5. **Generates** idiomatic Go tests following your codebase conventions
6. **Executes** tests and auto-fixes errors (up to 3 retries)
7. **Creates** a new branch from your specified `base_branch`
8. **Pushes** the tests to GitHub
9. **Opens** a PR against your specified `base_branch`
10. **Posts** a detailed test report as a PR comment

All of this happens automatically in the background while you can check the status using the request ID!

---

*Built with LangGraph, Pragya LLM, ChromaDB, and FastAPI*
