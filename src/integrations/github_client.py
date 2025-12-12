"""
GitHub API client for PR operations.
"""

import base64
from typing import Any, Optional, Union, List

import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import get_settings

logger = structlog.get_logger()


class GitHubClient:
    """
    GitHub API client for interacting with repositories and PRs.
    
    Uses GitHub REST API v3.
    """

    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client.
        
        Args:
            token: GitHub PAT. If not provided, reads from settings.
        """
        settings = get_settings()
        self.token = token or settings.github_token
        self.base_url = settings.github_api_url
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=self.headers,
            timeout=30.0,
        )

    def __del__(self):
        """Cleanup HTTP client."""
        if hasattr(self, "_client"):
            self._client.close()

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> Union[dict[str, Any], List[dict[str, Any]], str]:
        """
        Make an HTTP request to GitHub API.
        
        Args:
            method: HTTP method
            path: API path (without base URL)
            **kwargs: Additional arguments for httpx
            
        Returns:
            Response JSON or text
            
        Raises:
            httpx.HTTPStatusError: For non-2xx responses
        """
        response = self._client.request(method, path, **kwargs)
        response.raise_for_status()

        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type:
            return response.json()
        return response.text

    def get_pull_request(
        self,
        owner: str,
        repo: str,
        pr_number: int,
    ) -> dict[str, Any]:
        """
        Get pull request details.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number
            
        Returns:
            PR data dictionary
        """
        path = f"/repos/{owner}/{repo}/pulls/{pr_number}"
        logger.debug("fetching_pr", path=path)
        return self._request("GET", path)

    def get_pull_request_diff(
        self,
        owner: str,
        repo: str,
        pr_number: int,
    ) -> str:
        """
        Get pull request diff.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number
            
        Returns:
            Diff as string
        """
        path = f"/repos/{owner}/{repo}/pulls/{pr_number}"
        # Use different Accept header for diff
        headers = {**self.headers, "Accept": "application/vnd.github.v3.diff"}
        response = self._client.get(path, headers=headers)
        response.raise_for_status()
        return response.text

    def get_pull_request_files(
        self,
        owner: str,
        repo: str,
        pr_number: int,
    ) -> list[dict[str, Any]]:
        """
        Get list of files changed in PR.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number
            
        Returns:
            List of file change data
        """
        path = f"/repos/{owner}/{repo}/pulls/{pr_number}/files"
        logger.debug("fetching_pr_files", path=path)
        
        # Handle pagination
        files = []
        page = 1
        while True:
            response = self._request("GET", path, params={"page": page, "per_page": 100})
            if not response:
                break
            files.extend(response)
            if len(response) < 100:
                break
            page += 1
        
        return files

    def get_pull_request_commits(
        self,
        owner: str,
        repo: str,
        pr_number: int,
    ) -> list[dict[str, Any]]:
        """
        Get commits in PR.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number
            
        Returns:
            List of commit data
        """
        path = f"/repos/{owner}/{repo}/pulls/{pr_number}/commits"
        logger.debug("fetching_pr_commits", path=path)
        return self._request("GET", path)

    def get_file_content(
        self,
        owner: str,
        repo: str,
        file_path: str,
        ref: str = "main",
    ) -> str:
        """
        Get file content from repository.
        
        Args:
            owner: Repository owner
            repo: Repository name
            file_path: Path to file in repository
            ref: Branch/tag/SHA reference
            
        Returns:
            File content as string
        """
        path = f"/repos/{owner}/{repo}/contents/{file_path}"
        logger.debug("fetching_file", path=path, ref=ref)
        
        response = self._request("GET", path, params={"ref": ref})
        
        if isinstance(response, dict) and "content" in response:
            content = response["content"]
            encoding = response.get("encoding", "base64")
            
            if encoding == "base64":
                return base64.b64decode(content).decode("utf-8")
            return content
        
        return ""

    def list_pull_requests(
        self,
        owner: str,
        repo: str,
        state: str = "open",
        head: Optional[str] = None,
        base: Optional[str] = None,
    ) -> List[dict[str, Any]]:
        """
        List pull requests.
        
        Args:
            owner: Repository owner
            repo: Repository name
            state: PR state (open, closed, all)
            head: Filter by head branch (format: user:ref-name or organization:ref-name)
            base: Filter by base branch
            
        Returns:
            List of PR data dictionaries
        """
        path = f"/repos/{owner}/{repo}/pulls"
        params = {"state": state}
        if head:
            params["head"] = head
        if base:
            params["base"] = base
        
        logger.debug("listing_prs", path=path, params=params)
        result = self._request("GET", path, params=params)
        
        # Ensure we return a list
        if isinstance(result, list):
            return result
        return [result] if result else []
    
    def close_pull_request(
        self,
        owner: str,
        repo: str,
        pr_number: int,
        comment: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Close a pull request.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number to close
            comment: Optional comment to add before closing
            
        Returns:
            Updated PR data
        """
        # Add comment if provided
        if comment:
            self.add_pr_comment(owner, repo, pr_number, comment)
        
        # Close the PR by updating state to closed
        path = f"/repos/{owner}/{repo}/pulls/{pr_number}"
        logger.info("closing_pr", pr_number=pr_number)
        
        return self._request(
            "PATCH",
            path,
            json={"state": "closed"},
        )

    def create_pull_request(
        self,
        owner: str,
        repo: str,
        title: str,
        body: str,
        head: str,
        base: str,
    ) -> dict[str, Any]:
        """
        Create a pull request.
        
        Args:
            owner: Repository owner
            repo: Repository name
            title: PR title
            body: PR description
            head: Head branch (source)
            base: Base branch (target)
            
        Returns:
            Created PR data
        """
        path = f"/repos/{owner}/{repo}/pulls"
        logger.info(
            "creating_pr",
            path=path,
            title=title,
            head=head,
            base=base,
        )
        
        return self._request(
            "POST",
            path,
            json={
                "title": title,
                "body": body,
                "head": head,
                "base": base,
            },
        )

    def add_pr_comment(
        self,
        owner: str,
        repo: str,
        pr_number: int,
        body: str,
    ) -> dict[str, Any]:
        """
        Add a comment to a PR.
        
        Args:
            owner: Repository owner
            repo: Repository name
            pr_number: PR number
            body: Comment body
            
        Returns:
            Created comment data
        """
        path = f"/repos/{owner}/{repo}/issues/{pr_number}/comments"
        logger.debug("adding_pr_comment", path=path)
        
        return self._request("POST", path, json={"body": body})

    def get_repository(
        self,
        owner: str,
        repo: str,
    ) -> dict[str, Any]:
        """
        Get repository information.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            Repository data
        """
        path = f"/repos/{owner}/{repo}"
        return self._request("GET", path)

    def create_check_run(
        self,
        owner: str,
        repo: str,
        name: str,
        head_sha: str,
        status: str = "in_progress",
        details_url: str = "",
    ) -> dict[str, Any]:
        """
        Create a check run on a commit.
        
        Args:
            owner: Repository owner
            repo: Repository name
            name: Name of the check
            head_sha: The SHA of the commit
            status: Check status (queued, in_progress, completed)
            details_url: URL with more details
            
        Returns:
            Created check run data
        """
        path = f"/repos/{owner}/{repo}/check-runs"
        logger.info(
            "creating_check_run",
            name=name,
            head_sha=head_sha[:8],
            status=status,
        )
        
        payload = {
            "name": name,
            "head_sha": head_sha,
            "status": status,
        }
        
        if details_url:
            payload["details_url"] = details_url
        
        return self._request("POST", path, json=payload)

    def update_check_run(
        self,
        owner: str,
        repo: str,
        check_run_id: int,
        status: str = "completed",
        conclusion: str = "success",
        title: str = "",
        summary: str = "",
        text: str = "",
    ) -> dict[str, Any]:
        """
        Update a check run with results.
        
        Args:
            owner: Repository owner
            repo: Repository name
            check_run_id: ID of the check run
            status: Check status (queued, in_progress, completed)
            conclusion: Final conclusion (success, failure, neutral, cancelled, skipped, timed_out, action_required)
            title: Title for the check output
            summary: Summary of the check results
            text: Detailed text (markdown supported)
            
        Returns:
            Updated check run data
        """
        path = f"/repos/{owner}/{repo}/check-runs/{check_run_id}"
        logger.info(
            "updating_check_run",
            check_run_id=check_run_id,
            status=status,
            conclusion=conclusion,
        )
        
        payload: dict[str, Any] = {
            "status": status,
        }
        
        if status == "completed":
            payload["conclusion"] = conclusion
        
        if title or summary or text:
            payload["output"] = {}
            if title:
                payload["output"]["title"] = title
            if summary:
                payload["output"]["summary"] = summary
            if text:
                payload["output"]["text"] = text
        
        return self._request("PATCH", path, json=payload)

    def get_commit_sha(
        self,
        owner: str,
        repo: str,
        branch: str,
    ) -> str:
        """
        Get the latest commit SHA for a branch.
        
        Args:
            owner: Repository owner
            repo: Repository name
            branch: Branch name
            
        Returns:
            Commit SHA
        """
        path = f"/repos/{owner}/{repo}/commits/{branch}"
        response = self._request("GET", path)
        return response.get("sha", "") if isinstance(response, dict) else ""

