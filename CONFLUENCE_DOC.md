# Auto Test Generator

---

## Objective

**Auto Test Generator** is an AI-powered system that automatically generates comprehensive Go unit tests for GitHub Pull Requests.

**Core Value Proposition:**
- **Reduces test-writing effort** — AI generates a significant portion of test code, giving developers a strong starting point
- **Developer review expected** — Generated PRs are meant to be reviewed; developers can refine, fix edge cases the AI missed, and push updates
- **Accelerates the testing process** — Instead of writing tests from scratch, developers iterate on AI-generated code
- **Maintains code consistency** — Follows existing test patterns and conventions from your codebase via RAG

**What It Does:**

| Step | Action |
|------|--------|
| 1 | Fetches PR code changes (diff, files, functions) |
| 2 | Analyzes changes using RAG-powered context |
| 3 | Plans test scenarios (business logic, edge cases, errors) |
| 4 | Generates idiomatic Go unit tests |
| 5 | Validates tests with auto-fix (up to 3 retries) |
| 6 | Creates a new PR with generated tests |
| 7 | Posts detailed test report as PR comment |

---

## Tech Stack

| Component | Technology | Version / Model | Purpose |
|-----------|------------|-----------------|---------|
| **Orchestration** | LangGraph | `0.6.11` | Stateful workflow with conditional routing |
| **LLM** | Pragya LLM | `openai-gpt-oss-120b-1-0` | Test planning, generation, error fixing |
| **Vector DB** | ChromaDB | `1.3.5` | RAG code context storage |
| **Embeddings** | Sentence Transformers | `5.1.2` (`all-MiniLM-L6-v2`) | Code similarity search (384-dim vectors) |
| **API Server** | FastAPI + Uvicorn | `0.124.0` / `0.38.0` | REST endpoints, Slack webhooks |
| **Git Integration** | PyGithub + GitPython | `2.8.1` / `3.1.45` | PR fetching, branch creation |
| **Go Parsing** | tree-sitter-go | `0.20.0` | AST-based function extraction |
| **Slack** | slack-sdk | `3.39.0` | Slash command integration |
| **Language** | Python | `3.9.6` | Runtime |
| **Target** | Go | `1.19+` | Test generation target |
| **LangChain** | langchain-core | `0.3.80` | LLM abstractions |
| **HTTP Client** | httpx | `0.28.1` | Async HTTP for LLM calls |
| **Retry Logic** | tenacity | `9.1.2` | Exponential backoff for API calls |
| **Logging** | structlog | `25.5.0` | Structured JSON logging |
| **Validation** | Pydantic | `2.12.5` | Configuration & data validation |

---

## Architecture Diagram

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'darkMode': true, 'background': '#000000', 'primaryColor': '#000000', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#ffffff', 'lineColor': '#ffffff', 'secondaryColor': '#1a1a1a', 'tertiaryColor': '#2d2d2d', 'mainBkg': '#000000', 'secondBkg': '#1a1a1a', 'tertiaryBkg': '#2d2d2d', 'border1': '#ffffff', 'border2': '#ffffff', 'arrowheadColor': '#ffffff', 'fontFamily': 'arial', 'fontSize': '16px', 'textColor': '#ffffff', 'nodeBorder': '#ffffff', 'clusterBkg': '#0a0a0a', 'clusterBorder': '#ffffff', 'edgeLabelBackground': '#000000'}}}%%

flowchart TD
    API[POST /api/generate-tests]
    SLACK[POST /slack/events]
    
    WQ[Worker Queue]
    
    PR[PR Context Fetcher]
    RAG[RAG Context Resolver]
    PLAN[Test Planner]
    MOD[Go Module Setup]
    GEN[Test Generator]
    EXEC[Test Executor]
    ERR[Error Resolver]
    GIT[Git Operator]
    CREATE[PR Creator]
    REPORT[Test Report]
    
    GITHUB[(GitHub API)]
    LLM[(Pragya LLM)]
    CHROMA[(ChromaDB)]
    
    API --> WQ
    SLACK --> WQ
    WQ --> PR
    
    PR --> RAG
    RAG --> PLAN
    PLAN --> MOD
    MOD --> GEN
    GEN --> EXEC
    
    EXEC -->|Pass| GIT
    EXEC -->|Fail & Retry < 3| ERR
    ERR --> GEN
    
    GIT --> CREATE
    CREATE --> REPORT
    
    PR -.-> GITHUB
    RAG -.-> CHROMA
    PLAN -.-> LLM
    GEN -.-> LLM
    ERR -.-> LLM
    CREATE -.-> GITHUB
    REPORT -.-> GITHUB
    
    style API fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style SLACK fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style WQ fill:#1a1a1a,stroke:#fff,stroke-width:2px,color:#fff
    style PR fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style RAG fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style PLAN fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style MOD fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style GEN fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style EXEC fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style ERR fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style GIT fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style CREATE fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style REPORT fill:#000,stroke:#fff,stroke-width:2px,color:#fff
    style GITHUB fill:#1a1a1a,stroke:#fff,stroke-width:2px,color:#fff
    style LLM fill:#1a1a1a,stroke:#fff,stroke-width:2px,color:#fff
    style CHROMA fill:#1a1a1a,stroke:#fff,stroke-width:2px,color:#fff
```

---

## Sequence Diagram

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': { 'darkMode': true, 'background': '#000000', 'primaryColor': '#000000', 'primaryTextColor': '#ffffff', 'primaryBorderColor': '#ffffff', 'secondaryColor': '#1a1a1a', 'tertiaryColor': '#2d2d2d', 'lineColor': '#ffffff', 'textColor': '#ffffff', 'mainBkg': '#000000', 'secondBkg': '#1a1a1a', 'labelTextColor': '#ffffff', 'signalColor': '#ffffff', 'signalTextColor': '#ffffff', 'actorBorder': '#ffffff', 'actorBkg': '#000000', 'actorTextColor': '#ffffff', 'actorLineColor': '#ffffff', 'activationBorderColor': '#ffffff', 'activationBkgColor': '#1a1a1a', 'sequenceNumberColor': '#000000', 'noteBkgColor': '#1a1a1a', 'noteBorderColor': '#ffffff', 'noteTextColor': '#ffffff'}}}%%

sequenceDiagram
    participant U as User
    participant A as API
    participant W as Worker
    participant G as Graph
    participant GH as GitHub
    participant C as ChromaDB
    participant L as LLM
    
    U->>A: POST /generate-tests
    A->>W: Queue request
    A-->>U: request_id
    
    W->>G: Start workflow
    
    Note over G: Fetch PR Context
    G->>GH: Get PR details
    GH-->>G: diff + files
    
    Note over G: RAG Context
    G->>C: Query similar code
    C-->>G: context
    
    Note over G: Plan Tests
    G->>L: Generate plan
    L-->>G: test plan
    
    Note over G: Setup Go Modules
    G->>G: go mod tidy
    
    Note over G: Generate Tests
    G->>L: Generate code
    L-->>G: test code
    
    Note over G: Execute Tests
    G->>G: go test
    
    alt Tests fail & retry < 3
        Note over G: Fix Errors
        G->>L: Fix issues
        L-->>G: fixed code
        G->>G: Retry
    end
    
    Note over G: Git Operations
    G->>G: commit + push
    
    Note over G: Create PR
    G->>GH: Create PR
    GH-->>G: PR URL
    
    Note over G: Post Report
    G->>GH: Comment
    GH-->>G: Done
    
    G-->>W: Complete
    
    U->>A: GET /status
    A-->>U: success + PR URL
```

---

## Use of Cursor

Cursor AI IDE was instrumental in building this project:

| Use Case | How Cursor Helped |
|----------|-------------------|
| **Code Generation** | Generated boilerplate for LangGraph nodes, FastAPI endpoints |
| **Refactoring** | Restructured monolithic code into modular node-based architecture |
| **Debugging** | Identified issues in LLM response parsing and test validation |
| **Documentation** | Auto-generated docstrings and README sections |
| **Code Review** | Suggested improvements for error handling and retry logic |
| **Test Writing** | Helped create test fixtures and mock patterns |

**Key Cursor Features Used:**
- **Agent Mode**: Multi-file edits across nodes, state, and integrations
- **Codebase Indexing**: Quick navigation across 20+ Python files
- **Inline Edits**: Rapid iteration on LLM prompts
- **Terminal Integration**: Running tests and debugging within IDE

---

## Demo Video

*[Insert demo video link here]*

**Demo Flow:**

1. **Trigger**: User sends PR URL via API or Slack command
2. **Processing**: System analyzes PR, generates tests (visible in logs)
3. **Output**: New PR created with test files + test report comment

**Key Moments to Highlight:**

| Timestamp | Action |
|-----------|--------|
| 0:00 | Send POST request with PR URL |
| 0:15 | Workflow starts, PR context fetched |
| 0:30 | RAG retrieves similar code patterns |
| 0:45 | LLM generates test plan |
| 1:00 | Test code generation |
| 1:30 | Test execution + auto-fix (if needed) |
| 2:00 | New PR created with tests |
| 2:15 | Test report posted as PR comment |
---

## Code Examples

### 1. LangGraph Workflow Definition

```python
def create_test_generation_graph() -> StateGraph:
    """Create the LangGraph workflow for test generation."""
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("pr_context_fetcher", pr_context_fetcher.run)
    workflow.add_node("rag_context_resolver", rag_context_resolver.run)
    workflow.add_node("test_planner", test_planner.run)
    workflow.add_node("go_module_setup", go_module_setup.run)
    workflow.add_node("test_generator", test_generator.run)
    workflow.add_node("test_executor", test_executor.run)
    workflow.add_node("error_resolver", error_resolver.run)
    workflow.add_node("git_operator", git_operator.run)
    workflow.add_node("pr_creator", pr_creator.run)
    workflow.add_node("test_report_poster", test_report_poster.run)

    # Set entry point
    workflow.set_entry_point("pr_context_fetcher")

    # Add edges
    workflow.add_edge("pr_context_fetcher", "rag_context_resolver")
    workflow.add_edge("rag_context_resolver", "test_planner")
    workflow.add_edge("test_planner", "go_module_setup")
    workflow.add_edge("go_module_setup", "test_generator")
    workflow.add_edge("test_generator", "test_executor")

    # Conditional routing after test execution
    workflow.add_conditional_edges(
        "test_executor",
        should_retry_tests,
        {
            "retry": "error_resolver",
            "success": "git_operator",
            "fail": "failure_handler",
        },
    )

    return workflow.compile()
```

### 2. Agent State Schema

```python
@dataclass
class AgentState:
    """Complete state for the LangGraph agent."""

    # Input
    pr_url: str
    request_id: str = ""

    # Workflow tracking
    status: WorkflowStatus = WorkflowStatus.PENDING
    current_node: str = ""
    retry_count: int = 0

    # PR Context
    pr_info: Optional[PRInfo] = None
    code_changes: list[CodeChange] = field(default_factory=list)

    # RAG Context
    rag_context: Optional[RAGContext] = None

    # Test Planning & Generation
    test_plan: Optional[TestPlan] = None
    generated_tests: list[GeneratedTest] = field(default_factory=list)

    # Test Execution
    test_results: list[TestResult] = field(default_factory=list)
    last_test_result: Optional[TestResult] = None

    # Output
    created_pr: Optional[CreatedPR] = None
```

### 3. RAG Code Retriever

```python
class CodeRetriever:
    """Retrieves relevant code context from indexed repository."""

    def query(
        self,
        query: str,
        filter_type: Optional[str] = None,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """Query for relevant code using vector similarity."""
        
        # Generate query embedding
        query_embedding = self._embedding_model.embed(query)

        # Query ChromaDB collection
        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where={"code_type": filter_type} if filter_type else None,
        )

        return self._process_results(results)
```

### 4. API Endpoint

```python
@app.post("/api/generate-tests", response_model=GenerateTestsResponse)
async def generate_tests(request: GenerateTestsRequest):
    """API endpoint to trigger test generation."""
    
    # Submit to worker queue
    request_id = await worker_queue.submit_request(
        pr_url=request.pr_url,
        slack_channel=None,
    )

    return GenerateTestsResponse(
        request_id=request_id,
        status="queued",
        message=f"Check status at /api/status/{request_id}",
    )
```

---

## Project Structure

```
auto-test-generator/
├── src/
│   ├── main.py                 # FastAPI entry point
│   ├── config.py               # Configuration (Pydantic)
│   ├── worker.py               # Background task queue
│   │
│   ├── agents/
│   │   ├── graph.py            # LangGraph workflow
│   │   └── state.py            # Agent state schema
│   │
│   ├── nodes/                  # Workflow nodes
│   │   ├── pr_context_fetcher.py
│   │   ├── rag_context_resolver.py
│   │   ├── test_planner.py
│   │   ├── go_module_setup.py
│   │   ├── test_generator.py
│   │   ├── test_executor.py
│   │   ├── error_resolver.py
│   │   ├── git_operator.py
│   │   ├── pr_creator.py
│   │   └── test_report_poster.py
│   │
│   ├── integrations/
│   │   ├── github_client.py    # GitHub API
│   │   ├── pragya_llm.py       # LLM client
│   │   └── slack_bot.py        # Slack integration
│   │
│   ├── rag/
│   │   ├── indexer.py          # Code indexing
│   │   ├── embeddings.py       # Embedding model
│   │   ├── retriever.py        # Context retrieval
│   │   └── go_parser.py        # Go AST parsing
│   │
│   └── utils/
│       ├── prompts.py          # LLM prompts
│       └── go_test_utils.py    # Go test utilities
│
├── scripts/
│   ├── index_repo.py           # Index Go repository
│   └── run_local.py            # Local testing
│
└── tests/
    └── test_graph.py           # Unit tests
```

---

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/generate-tests` | POST | Trigger test generation for a PR |
| `/api/status/{request_id}` | GET | Check request status |
| `/health` | GET | Health check |
| `/slack/events` | POST | Slack webhook handler |

**Request Example:**
```json
POST /api/generate-tests
{
  "pr_url": "https://github.com/org/repo/pull/123"
}
```

**Response Example:**
```json
{
  "request_id": "abc123",
  "status": "queued",
  "message": "Check status at /api/status/abc123"
}
```

---

## Configuration

| Variable | Description |
|----------|-------------|
| `GITHUB_TOKEN` | GitHub PAT with `repo` scope |
| `REPO_PATH` | Local path to Go repository |
| `PRAGYA_LLM_BASE_URL` | Pragya LLM API endpoint |
| `PRAGYA_LLM_API_KEY` | Pragya LLM API key |
| `MAX_RETRIES` | Max error resolution attempts (default: 3) |

---

*Built with LangGraph, Pragya LLM, ChromaDB, and FastAPI*

