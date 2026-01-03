"""GitHub data connector."""
try:
    from github import Github
except ImportError:
    Github = None  # Will be handled gracefully

from typing import List, Optional
from datetime import datetime
import logging

from models import Task, TaskStatus
from config import settings

logger = logging.getLogger(__name__)


class GitHubConnector:
    """Connector for fetching data from GitHub."""
    
    def __init__(self):
        """Initialize GitHub connection."""
        if Github is None:
            raise ImportError("PyGithub package is not installed. Install it with: pip install PyGithub")
        self.github = Github(settings.github_token)
    
    def get_repo_issues(
        self,
        repo_name: str,
        state: str = "open",
        assignee: Optional[str] = None
    ) -> List[Task]:
        """Fetch issues from a GitHub repository."""
        try:
            repo = self.github.get_repo(repo_name)
            
            # Build query parameters
            query_params = {"state": state}
            if assignee:
                query_params["assignee"] = assignee
            
            issues = repo.get_issues(**query_params)
            
            tasks = []
            for issue in issues:
                try:
                    # Map GitHub state to our TaskStatus
                    status_map = {
                        "open": TaskStatus.TODO if not issue.pull_request else TaskStatus.IN_REVIEW,
                        "closed": TaskStatus.DONE,
                    }
                    task_status = status_map.get(issue.state, TaskStatus.TODO)
                    
                    # Extract assignee
                    assignee_name = None
                    if issue.assignees:
                        assignee_name = issue.assignees[0].login
                    
                    # Extract labels
                    labels = [label.name for label in issue.labels]
                    
                    # Estimate story points from labels (common practice)
                    story_points = None
                    for label in labels:
                        if label.startswith("story-points-") or label.startswith("SP-"):
                            try:
                                story_points = float(label.split("-")[-1])
                                break
                            except ValueError:
                                continue
                    
                    task = Task(
                        id=f"{repo_name}#{issue.number}",
                        title=issue.title,
                        description=issue.body,
                        status=task_status,
                        assignee=assignee_name,
                        story_points=story_points,
                        created_at=issue.created_at,
                        updated_at=issue.updated_at,
                        due_date=None,
                        labels=labels,
                        source="github"
                    )
                    tasks.append(task)
                except Exception as e:
                    logger.warning(f"Error processing issue {issue.number}: {e}")
                    continue
            
            logger.info(f"Fetched {len(tasks)} issues from GitHub repo {repo_name}")
            return tasks
            
        except Exception as e:
            logger.error(f"Error fetching GitHub issues: {e}")
            return []
    
    def get_pull_requests(self, repo_name: str, state: str = "open") -> List[dict]:
        """Fetch pull requests from a GitHub repository."""
        try:
            repo = self.github.get_repo(repo_name)
            pulls = repo.get_pulls(state=state)
            
            pr_data = []
            for pr in pulls:
                pr_data.append({
                    "id": f"{repo_name}#{pr.number}",
                    "title": pr.title,
                    "state": pr.state,
                    "author": pr.user.login,
                    "created_at": pr.created_at,
                    "updated_at": pr.updated_at,
                    "merged_at": pr.merged_at,
                    "additions": pr.additions,
                    "deletions": pr.deletions,
                    "reviewers": [r.login for r in pr.requested_reviewers],
                })
            
            return pr_data
        except Exception as e:
            logger.error(f"Error fetching pull requests: {e}")
            return []

