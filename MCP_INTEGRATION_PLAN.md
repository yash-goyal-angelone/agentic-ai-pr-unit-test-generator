# MCP Integration Plan for Auto-Test-Generator

## Overview
This document outlines how to integrate Model Context Protocol (MCP) servers into the auto-test-generator project to enhance functionality, maintainability, and extensibility.

## Current Architecture vs. MCP-Enhanced Architecture

### Current Flow
```
FastAPI → GitHub Client → Direct API Calls
       → RAG System → ChromaDB Direct Access
       → Test Executor → Subprocess Calls
```

### MCP-Enhanced Flow
```
FastAPI → MCP Client → MCP Servers (GitHub, Filesystem, Tools)
       → RAG System → MCP Vector DB Server
       → Test Executor → MCP Tools Server
```

## Recommended MCP Servers

### 1. GitHub MCP Server
**Purpose**: Standardized GitHub operations

**Benefits**:
- Built-in authentication and token management
- Automatic rate limiting
- Structured error handling
- Caching of frequently accessed data

**Integration Point**: Replace `src/integrations/github_client.py`

**Example Usage**:
```python
# Before (current)
from src.integrations.github_client import GitHubClient
client = GitHubClient(token=config.GITHUB_TOKEN)
pr_data = client.get_pull_request(owner, repo, pr_number)

# After (with MCP)
from mcp import Client
mcp_client = Client()
github_server = mcp_client.connect_to_server("github")
pr_data = github_server.call_tool("get_pull_request", {
    "owner": owner,
    "repo": repo,
    "pr_number": pr_number
})
```

### 2. Filesystem MCP Server
**Purpose**: Secure access to Go repository files

**Benefits**:
- Sandboxed file access
- Change tracking
- Workspace isolation (critical for your concurrent request handling)
- Better handling of large codebases

**Integration Point**: Enhance `src/nodes/pr_context_fetcher.py` and `src/rag/go_parser.py`

**Example Usage**:
```python
# Reading Go source files via MCP
fs_server = mcp_client.connect_to_server("filesystem")
source_code = fs_server.read_resource(f"file://{repo_path}/{file_path}")
```

### 3. Vector Database MCP Server
**Purpose**: Standardized interface to ChromaDB

**Benefits**:
- Abstraction layer over ChromaDB
- Easier to switch vector databases in the future
- Built-in embedding management
- Query optimization

**Integration Point**: Replace direct ChromaDB access in `src/rag/retriever.py`

**Example Usage**:
```python
# Before (current)
from chromadb import Client as ChromaClient
chroma_client = ChromaClient()
collection = chroma_client.get_collection("code_embeddings")
results = collection.query(query_embedding, n_results=5)

# After (with MCP)
vector_server = mcp_client.connect_to_server("chromadb")
results = vector_server.call_tool("semantic_search", {
    "collection": "code_embeddings",
    "query": query_text,
    "n_results": 5
})
```

### 4. Tools Execution MCP Server
**Purpose**: Sandboxed execution of Go commands

**Benefits**:
- Isolated execution environments
- Better output capture and parsing
- Timeout management
- Resource limits

**Integration Point**: Replace subprocess calls in `src/nodes/test_executor.py` and `src/nodes/go_module_setup.py`

**Example Usage**:
```python
# Before (current)
import subprocess
result = subprocess.run(
    ["go", "test", "-v", "./..."],
    cwd=repo_path,
    capture_output=True
)

# After (with MCP)
tools_server = mcp_client.connect_to_server("tools")
result = tools_server.call_tool("execute_command", {
    "command": ["go", "test", "-v", "./..."],
    "cwd": repo_path,
    "timeout": 300
})
```

### 5. Slack MCP Server (Optional)
**Purpose**: Standardized Slack integration

**Benefits**:
- Better message formatting
- Thread management
- File uploads for test reports
- Interactive components

**Integration Point**: Replace `src/integrations/slack_bot.py`

## Implementation Phases

### Phase 1: Setup MCP Infrastructure (Week 1)
1. Install MCP Python SDK: `pip install mcp`
2. Create MCP client wrapper: `src/integrations/mcp_client.py`
3. Configure MCP servers in `.env`:
   ```
   MCP_GITHUB_SERVER_URL=http://localhost:3001
   MCP_FILESYSTEM_SERVER_URL=http://localhost:3002
   MCP_VECTOR_DB_SERVER_URL=http://localhost:3003
   ```
4. Add MCP server configurations to `docker-compose.yml`

### Phase 2: Migrate GitHub Integration (Week 2)
1. Deploy GitHub MCP server
2. Create adapter layer to maintain existing interface
3. Gradually migrate `src/integrations/github_client.py` methods
4. Update tests

### Phase 3: Migrate RAG System (Week 3)
1. Deploy Vector DB MCP server
2. Migrate `src/rag/retriever.py` to use MCP
3. Update indexing script: `scripts/index_repo.py`
4. Benchmark performance vs. direct ChromaDB access

### Phase 4: Migrate Tool Execution (Week 4)
1. Deploy Tools MCP server
2. Migrate `src/nodes/test_executor.py`
3. Migrate `src/nodes/go_module_setup.py`
4. Add better error parsing and retry logic

### Phase 5: Optional Enhancements (Week 5+)
1. Add Slack MCP server
2. Add custom MCP server for Pragya LLM
3. Create MCP server for Git operations
4. Add monitoring and observability via MCP

## Benefits Summary

### For Your Current Pain Points

1. **Workspace Isolation** (mentioned in your code):
   - MCP Filesystem server provides better isolation
   - Each request gets a sandboxed view of the repository

2. **Error Handling**:
   - MCP servers have standardized error responses
   - Better retry logic and circuit breakers

3. **Scalability**:
   - MCP servers can be deployed independently
   - Easier to scale specific components (e.g., more GitHub API servers)

4. **Testing**:
   - Mock MCP servers for unit tests
   - No need to mock GitHub API, filesystem, etc.

5. **Observability**:
   - MCP provides built-in logging and tracing
   - Easier to debug cross-service issues

## Example: MCP Client Wrapper

```python
# src/integrations/mcp_client.py
from mcp import Client
from typing import Optional, Dict, Any
import structlog

logger = structlog.get_logger()

class MCPClientManager:
    """Manages connections to MCP servers."""
    
    def __init__(self):
        self._clients: Dict[str, Any] = {}
        self._initialize_servers()
    
    def _initialize_servers(self):
        """Initialize connections to all MCP servers."""
        from src.config import config
        
        # GitHub server
        if config.MCP_GITHUB_SERVER_URL:
            self._clients["github"] = Client(config.MCP_GITHUB_SERVER_URL)
            logger.info("Connected to GitHub MCP server")
        
        # Filesystem server
        if config.MCP_FILESYSTEM_SERVER_URL:
            self._clients["filesystem"] = Client(config.MCP_FILESYSTEM_SERVER_URL)
            logger.info("Connected to Filesystem MCP server")
        
        # Vector DB server
        if config.MCP_VECTOR_DB_SERVER_URL:
            self._clients["vector_db"] = Client(config.MCP_VECTOR_DB_SERVER_URL)
            logger.info("Connected to Vector DB MCP server")
    
    def get_server(self, name: str):
        """Get an MCP server client by name."""
        if name not in self._clients:
            raise ValueError(f"MCP server '{name}' not configured")
        return self._clients[name]
    
    async def call_tool(self, server: str, tool: str, params: Dict[str, Any]) -> Any:
        """Call a tool on an MCP server."""
        try:
            client = self.get_server(server)
            result = await client.call_tool(tool, params)
            return result
        except Exception as e:
            logger.error(f"MCP tool call failed", server=server, tool=tool, error=str(e))
            raise

# Global MCP client manager
mcp_manager = MCPClientManager()
```

## Migration Strategy

### Backward Compatibility
- Keep existing interfaces intact
- Use adapter pattern to wrap MCP calls
- Gradual migration, component by component

### Example Adapter
```python
# src/integrations/github_client.py (updated)
from src.integrations.mcp_client import mcp_manager

class GitHubClient:
    """GitHub API client (now using MCP)."""
    
    def __init__(self, token: str):
        self.token = token
        self.use_mcp = True  # Feature flag
    
    async def get_pull_request(self, owner: str, repo: str, pr_number: int):
        """Fetch PR details."""
        if self.use_mcp:
            # Use MCP server
            return await mcp_manager.call_tool("github", "get_pull_request", {
                "owner": owner,
                "repo": repo,
                "pr_number": pr_number
            })
        else:
            # Fallback to direct API (existing code)
            # ... existing implementation ...
            pass
```

## Monitoring and Observability

### MCP Server Health Checks
Add health check endpoints for all MCP servers:

```python
# Add to src/main.py
@app.get("/health/mcp")
async def mcp_health_check():
    """Check health of all MCP servers."""
    from src.integrations.mcp_client import mcp_manager
    
    health = {}
    for server_name in ["github", "filesystem", "vector_db"]:
        try:
            client = mcp_manager.get_server(server_name)
            # Call health check tool
            status = await client.call_tool("health", {})
            health[server_name] = "healthy"
        except Exception as e:
            health[server_name] = f"unhealthy: {str(e)}"
    
    return health
```

## Cost-Benefit Analysis

### Costs
- Initial setup time: ~2-3 weeks
- Learning curve for team
- Additional infrastructure (MCP servers)
- Potential performance overhead (network calls)

### Benefits
- Better separation of concerns
- Easier testing and mocking
- Improved error handling
- Better scalability
- Future-proof architecture
- Easier to add new integrations

## Recommendation

**Start with Phase 1 and Phase 2** (GitHub integration) as a proof of concept. This will:
1. Validate the MCP approach for your use case
2. Provide immediate benefits (better GitHub API handling)
3. Minimal risk (can fallback to direct API)
4. Learn MCP patterns before full migration

## Resources

- MCP Specification: https://modelcontextprotocol.io/
- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk
- Example MCP Servers: https://github.com/modelcontextprotocol/servers
- Community MCP Servers: https://github.com/punkpeye/awesome-mcp-servers

## Next Steps

1. Review this plan with the team
2. Set up a development environment with MCP servers
3. Create a spike/POC for GitHub integration
4. Measure performance and developer experience
5. Decide on full migration or hybrid approach
