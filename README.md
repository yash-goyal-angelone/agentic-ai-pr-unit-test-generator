# 🧪 Auto Test Generator

An **AI-powered system** that automatically generates comprehensive Go unit tests for GitHub Pull Requests using LangGraph workflows, RAG (Retrieval Augmented Generation), and Pragya LLM.

## 🎯 What It Does

When you provide a GitHub PR URL, this system:

1. **Fetches** all code changes from the PR (diff, files, functions)
2. **Analyzes** the changes using RAG-powered context from your codebase
3. **Plans** what needs testing (identifies business logic, edge cases, error scenarios)
4. **Generates** idiomatic Go unit tests that test **actual business logic**, not just edge cases
5. **Validates** tests by running them (with automatic error fixing, up to 3 retries)
6. **Creates** a new PR with the generated tests
7. **Posts** a detailed test report as a PR comment

---

## ✨ Key Features

### 🔍 Smart Test Generation
- **Line-by-line PR analysis**: Analyzes every conditional branch (if/else, switch/case)
- **Business logic focus**: Tests the actual computed values, not just "doesn't crash"
- **Table-driven tests**: Generates idiomatic Go tests following repo conventions
- **Mock generation**: Creates mock structs for dependencies

### 🛠️ Robust Error Handling
- **Auto-fix compilation errors**: LLM fixes import issues, syntax errors, type mismatches
- **Up to 3 retries**: Iteratively fixes failing tests
- **Truncation prevention**: Uses `max_tokens=8192` to prevent incomplete code
- **Post-processing**: Automatic fixes for common LLM mistakes (trailing commas, self-imports)

### 📊 Detailed Reporting
- **Accurate test counting**: Counts actual `func TestXxx` functions, not just files
- **PR comments**: Posts detailed test report with pass/fail status
- **Progress tracking**: Shows test generation progress in logs

### 🔧 Commented Tests for Unmockable Dependencies
When a function depends on concrete structs that can't be mocked:
- Generates **complete test code inside comments**
- Includes **mock struct definitions**
- Provides **refactoring recommendations**
- Developers just need to: 1) Refactor 2) Uncomment 3) Run

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       AUTO TEST GENERATOR SYSTEM                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────┐     ┌─────────────────────────────────────────────────┐  │
│  │   API        │     │              LANGGRAPH WORKFLOW                 │  │
│  │   /api/      │────▶│                                                 │  │
│  │   generate-  │     │  PR_CONTEXT ──▶ RAG_CONTEXT ──▶ TEST_PLANNER   │  │
│  │   tests      │     │       │                              │          │  │
│  └──────────────┘     │       ▼                              ▼          │  │
│                       │  GO_MODULE_SETUP             TEST_GENERATOR     │  │
│                       │       │                              │          │  │
│                       │       ▼                              ▼          │  │
│                       │  TEST_EXECUTOR ◀───────── ERROR_RESOLVER        │  │
│                       │       │                    (max 3 retries)      │  │
│                       │       ▼                                         │  │
│                       │  GIT_OPERATOR ──▶ PR_CREATOR ──▶ TEST_REPORT   │  │
│                       └─────────────────────────────────────────────────┘  │
│                                                                             │
│  External Services:                                                         │
│  • GitHub API (fetch PRs, create PRs, post comments)                       │
│  • Pragya LLM (test planning, code generation, error fixing)               │
│  • ChromaDB (vector storage for RAG)                                       │
│  • Local Git (branch, commit, push)                                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
auto-test-generator/
├── README.md                    # This file
├── requirements.txt            # Python dependencies
├── pyproject.toml              # Python project config
├── Dockerfile                  # Container configuration
├── docker-compose.yml          # Multi-service orchestration
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
│
├── src/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management (Pydantic)
│   ├── worker.py               # Background task queue
│   │
│   ├── agents/
│   │   ├── graph.py            # LangGraph workflow definition
│   │   └── state.py            # Agent state schema (TypedDict)
│   │
│   ├── nodes/                  # Workflow nodes (each step)
│   │   ├── pr_context_fetcher.py      # Fetch PR details from GitHub
│   │   ├── rag_context_resolver.py    # Find similar code via RAG
│   │   ├── test_planner.py            # Plan what to test (LLM)
│   │   ├── go_module_setup.py         # Setup Go modules (tidy/vendor)
│   │   ├── test_generator.py          # Generate Go tests (LLM)
│   │   ├── test_executor.py           # Run go test
│   │   ├── error_resolver.py          # Fix failing tests (LLM)
│   │   ├── git_operator.py            # Git operations
│   │   ├── pr_creator.py              # Create PR on GitHub
│   │   └── test_report_poster.py      # Post test report
│   │
│   ├── integrations/
│   │   ├── github_client.py    # GitHub API wrapper
│   │   ├── pragya_llm.py       # Pragya LLM client
│   │   └── slack_bot.py        # Slack webhook handler
│   │
│   ├── rag/
│   │   ├── indexer.py          # Code indexing for RAG
│   │   ├── embeddings.py       # Embedding generation
│   │   ├── retriever.py        # Context retrieval
│   │   └── go_parser.py        # Go AST parsing
│   │
│   └── utils/
│       ├── prompts.py          # LLM prompts (test planning, generation)
│       └── go_test_utils.py    # Go test utilities
│
├── scripts/
│   ├── index_repo.py           # Index a Go repository for RAG
│   └── run_local.py            # Local testing script
│
└── tests/
    ├── test_graph.py
    └── fixtures/
        ├── sample_pr.json
        └── sample_generated_test.go
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Go 1.19+ (for running generated tests)
- Access to Pragya LLM (internal)
- GitHub Personal Access Token with `repo` scope

### Installation

```bash
# Clone the repository
git clone <repo-url>
cd auto-test-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file and configure
cp .env.example .env
# Edit .env with your values (GITHUB_TOKEN, REPO_PATH, etc.)
```

### Index Your Repository (First Time Only)

```bash
python scripts/index_repo.py --repo-path /path/to/your/go/repo
```

### Run the Server

```bash
python -m uvicorn src.main:app --host 0.0.0.0 --port 8080
```

### Generate Tests for a PR

```bash
curl -X POST http://localhost:8080/api/generate-tests \
  -H "Content-Type: application/json" \
  -d '{"pr_url": "https://github.com/angel-one/amx-core/pull/1946"}'
```

---

## 🔌 API Endpoints

### Generate Tests
```
POST /api/generate-tests
Content-Type: application/json

{
  "pr_url": "https://github.com/owner/repo/pull/123"
}

Response:
{
  "request_id": "abc123",
  "status": "queued",
  "message": "Check status at /api/status/abc123"
}
```

### Check Status
```
GET /api/status/{request_id}

Response:
{
  "request_id": "abc123",
  "status": "success",
  "created_pr_url": "https://github.com/owner/repo/pull/456"
}
```

### Health Check
```
GET /health
```

---

## ⚙️ Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `GITHUB_TOKEN` | GitHub PAT with `repo` scope | Required |
| `GITHUB_REPO_OWNER` | Default repository owner | Required |
| `GITHUB_REPO_NAME` | Default repository name | Required |
| `REPO_PATH` | Local path to Go repository | Required |
| `PRAGYA_LLM_BASE_URL` | Pragya LLM API endpoint | Required |
| `PRAGYA_LLM_API_KEY` | Pragya LLM API key | Required |
| `TEST_PASS_THRESHOLD` | Min pass % for success | `75` |
| `MAX_RETRIES` | Max error resolution attempts | `3` |
| `SKIP_PR_CREATION` | Skip creating PRs (debug) | `false` |
| `SKIP_GIT_PUSH` | Skip git push (debug) | `false` |

---

## 🧪 Test Quality

### What Gets Tested
- ✅ Each conditional branch (if/else, switch/case)
- ✅ Actual computed values (not just "no error")
- ✅ Error propagation paths
- ✅ Edge cases (nil, empty, boundary values)

### Test Structure
```go
// Table-driven tests for business logic
func TestFunction_ConditionalBranches(t *testing.T) {
    tests := []struct {
        name           string
        isEnabled      bool
        exchangeType   string
        expectedHash   string
    }{
        {
            name:         "Feature enabled with NSE",
            isEnabled:    true,
            exchangeType: "NSE_CM",
            expectedHash: "ACC123|POSITIONIO",
        },
        // ... more test cases
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            // Setup, execute, assert
        })
    }
}
```

### Commented Tests (for unmockable dependencies)
```go
/*
COMMENTED TEST: Test_GetCrossExchangeTokens_HappyPath

REASON: Function depends on ScripMasterPoller (concrete struct).

REFACTORING REQUIRED:
1. Add interface: type ScripMasterPollerInterface interface {...}
2. Change: var ScripMasterPoller *ConcreteType → var ScripMasterPoller Interface

AFTER REFACTORING, UNCOMMENT THIS:
-----------------------------------

type mockScripMasterPoller struct {...}

func (m *mockScripMasterPoller) GetScripInfoByToken(...) {...}

func Test_GetCrossExchangeTokens_HappyPath(t *testing.T) {
    // Complete test implementation
}
*/
```

---

## 📊 Sample Output

### Test Report (Posted as PR Comment)

```
## ✅ Auto-Generated Test Report

### 📊 Test Results Summary

| Metric | Value |
|--------|-------|
| Total Tests | 10 |
| Passed | ✅ 10 |
| Failed | ❌ 0 |
| Pass Rate | 100.0% |
| Status | Check Passed |

### 📝 Test Files Generated

| File | Functions Tested |
|------|------------------|
| utils/validator/aiGeneratedUnitTests_rms_validator_test.go | ValidateDeliveryProduct, GetCrossExchangeTokens |

### 📋 Test Coverage Details
- Functions Covered: 6
- Edge Cases: 28
- Error Scenarios: 13
```

---

## 🔄 Workflow Details

### Node Execution Flow

1. **PR_CONTEXT_FETCHER**: Fetches PR metadata, diff, and file contents from GitHub
2. **RAG_CONTEXT_RESOLVER**: Finds similar code/tests in your codebase using vector search
3. **TEST_PLANNER**: LLM creates a test plan identifying functions and scenarios
4. **GO_MODULE_SETUP**: Runs `go mod tidy/vendor/download` to setup dependencies
5. **TEST_GENERATOR**: LLM generates Go test code following repo patterns
6. **TEST_EXECUTOR**: Writes tests to disk and runs `go test`
7. **ERROR_RESOLVER**: If tests fail, LLM fixes the issues (up to 3 retries)
8. **GIT_OPERATOR**: Creates branch, commits, and pushes to GitHub
9. **PR_CREATOR**: Creates a new PR with the generated tests
10. **TEST_REPORT_POSTER**: Posts detailed test report as PR comment

### Error Resolution

When tests fail, the system:
1. Parses compile errors, test failures, and panic traces
2. Sends errors + code to LLM for fixing
3. Applies automatic post-processing fixes
4. Retries test execution (up to 3 times)

---

## 🛡️ Security

- All secrets via environment variables
- GitHub token requires only `repo` scope
- No secrets logged
- Local repository access only

---

## 📝 License

Internal use only - Angel One

---

*Built with LangGraph, Pragya LLM, ChromaDB, and FastAPI*
