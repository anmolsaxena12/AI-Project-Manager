"""Jira data connector."""
from jira import JIRA
from typing import List, Optional
from datetime import datetime
import logging

from models import Task, TaskStatus
from config import settings

logger = logging.getLogger(__name__)


class JiraConnector:
    """Connector for fetching data from Jira."""
    
    def __init__(self):
        """Initialize Jira connection."""
        if JIRA is None:
            raise ImportError("jira package is not installed. Install it with: pip install jira")
        self.jira = JIRA(
            server=settings.jira_server,
            basic_auth=(settings.jira_email, settings.jira_api_token)
        )
    
    def get_project_tasks(
        self,
        project_key: str,
        status: Optional[str] = None,
        assignee: Optional[str] = None
    ) -> List[Task]:
        """Fetch tasks from a Jira project."""
        try:
            jql = f"project = {project_key}"
            if status:
                jql += f" AND status = '{status}'"
            if assignee:
                jql += f" AND assignee = '{assignee}'"
            
            issues = self.jira.search_issues(jql, expand='changelog', maxResults=1000)
            
            tasks = []
            for issue in issues:
                try:
                    # Map Jira status to our TaskStatus enum
                    status_map = {
                        "To Do": TaskStatus.TODO,
                        "In Progress": TaskStatus.IN_PROGRESS,
                        "In Review": TaskStatus.IN_REVIEW,
                        "Done": TaskStatus.DONE,
                        "Blocked": TaskStatus.BLOCKED,
                    }
                    
                    jira_status = issue.fields.status.name
                    task_status = status_map.get(jira_status, TaskStatus.TODO)
                    
                    # Extract story points
                    story_points = None
                    if hasattr(issue.fields, 'customfield_10016'):  # Common story points field
                        story_points = issue.fields.customfield_10016
                    
                    # Extract assignee
                    assignee_name = None
                    if issue.fields.assignee:
                        assignee_name = issue.fields.assignee.displayName
                    
                    # Extract dates
                    created = datetime.strptime(
                        issue.fields.created.split('T')[0],
                        '%Y-%m-%d'
                    )
                    updated = datetime.strptime(
                        issue.fields.updated.split('T')[0],
                        '%Y-%m-%d'
                    )
                    
                    # Extract labels
                    labels = issue.fields.labels if hasattr(issue.fields, 'labels') else []
                    
                    task = Task(
                        id=issue.key,
                        title=issue.fields.summary,
                        description=getattr(issue.fields, 'description', None),
                        status=task_status,
                        assignee=assignee_name,
                        story_points=story_points,
                        created_at=created,
                        updated_at=updated,
                        due_date=None,  # Jira due dates need special handling
                        labels=list(labels),
                        source="jira"
                    )
                    tasks.append(task)
                except Exception as e:
                    logger.warning(f"Error processing issue {issue.key}: {e}")
                    continue
            
            logger.info(f"Fetched {len(tasks)} tasks from Jira project {project_key}")
            return tasks
            
        except Exception as e:
            logger.error(f"Error fetching Jira tasks: {e}")
            return []
    
    def get_sprint_data(self, board_id: int, sprint_id: int) -> dict:
        """Fetch sprint data from Jira."""
        try:
            # This is a simplified version - actual implementation would use Jira API
            sprint = self.jira.sprint(sprint_id)
            issues = self.jira.search_issues(
                f"sprint = {sprint_id}",
                maxResults=1000
            )
            
            planned_points = 0
            completed_points = 0
            
            for issue in issues:
                if hasattr(issue.fields, 'customfield_10016'):
                    points = issue.fields.customfield_10016 or 0
                    if issue.fields.status.name == "Done":
                        completed_points += points
                    planned_points += points
            
            return {
                "sprint_id": str(sprint_id),
                "sprint_name": sprint.name,
                "start_date": datetime.fromisoformat(sprint.startDate) if sprint.startDate else None,
                "end_date": datetime.fromisoformat(sprint.endDate) if sprint.endDate else None,
                "planned_points": planned_points,
                "completed_points": completed_points,
            }
        except Exception as e:
            logger.error(f"Error fetching sprint data: {e}")
            return {}

