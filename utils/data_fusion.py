"""Data fusion utilities for combining multi-source data."""
from typing import List, Dict, Any
from datetime import datetime
import pandas as pd
from collections import defaultdict

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import Task, TeamMember


class DataFusion:
    """Handles fusion of data from multiple sources."""
    
    @staticmethod
    def merge_tasks(jira_tasks: List[Task], github_tasks: List[Task]) -> List[Task]:
        """Merge tasks from multiple sources."""
        all_tasks = jira_tasks + github_tasks
        return all_tasks
    
    @staticmethod
    def aggregate_team_workload(tasks: List[Task]) -> Dict[str, TeamMember]:
        """Aggregate workload by team member."""
        member_data = defaultdict(lambda: {
            "workload": 0.0,
            "tasks": [],
            "active_tasks": []
        })
        
        for task in tasks:
            if task.assignee:
                points = task.story_points or 1.0  # Default to 1 if no points
                member_data[task.assignee]["workload"] += points
                member_data[task.assignee]["tasks"].append(task.id)
                
                if task.status.value in ["In Progress", "In Review"]:
                    member_data[task.assignee]["active_tasks"].append(task.id)
        
        team_members = {}
        for name, data in member_data.items():
            team_members[name] = TeamMember(
                name=name,
                email=f"{name}@example.com",  # Would be fetched from actual data
                current_workload=data["workload"],
                capacity=40.0,  # Default capacity
                active_tasks=data["active_tasks"]
            )
        
        return team_members
    
    @staticmethod
    def create_unified_timeline(
        tasks: List[Task],
        velocity_data: List[Dict],
        pr_data: List[Dict]
    ) -> pd.DataFrame:
        """Create a unified timeline from multiple data sources."""
        timeline_events = []
        
        # Add task events
        for task in tasks:
            timeline_events.append({
                "timestamp": task.created_at,
                "type": "task_created",
                "source": task.source,
                "id": task.id,
                "points": task.story_points or 0,
                "assignee": task.assignee
            })
            
            if task.status.value == "Done":
                timeline_events.append({
                    "timestamp": task.updated_at,
                    "type": "task_completed",
                    "source": task.source,
                    "id": task.id,
                    "points": task.story_points or 0,
                    "assignee": task.assignee
                })
        
        # Add velocity events
        for vd in velocity_data:
            timeline_events.append({
                "timestamp": vd.get("end_date", datetime.now()),
                "type": "sprint_completed",
                "source": "jira",
                "id": vd.get("sprint_id", ""),
                "points": vd.get("completed_points", 0),
                "assignee": None
            })
        
        # Add PR events
        for pr in pr_data:
            if pr.get("merged_at"):
                timeline_events.append({
                    "timestamp": pr["merged_at"],
                    "type": "pr_merged",
                    "source": "github",
                    "id": pr.get("id", ""),
                    "points": 0,
                    "assignee": pr.get("author")
                })
        
        # Convert to DataFrame and sort
        df = pd.DataFrame(timeline_events)
        if not df.empty:
            df = df.sort_values("timestamp")
        
        return df
    
    @staticmethod
    def calculate_cross_source_metrics(
        tasks: List[Task],
        velocity_data: List[Dict]
    ) -> Dict[str, Any]:
        """Calculate metrics that span multiple data sources."""
        jira_tasks = [t for t in tasks if t.source == "jira"]
        github_tasks = [t for t in tasks if t.source == "github"]
        
        total_points = sum(t.story_points or 0 for t in tasks)
        completed_points = sum(
            t.story_points or 0 
            for t in tasks 
            if t.status.value == "Done"
        )
        
        completion_rate = (completed_points / total_points * 100) if total_points > 0 else 0
        
        return {
            "total_tasks": len(tasks),
            "jira_tasks": len(jira_tasks),
            "github_tasks": len(github_tasks),
            "total_points": total_points,
            "completed_points": completed_points,
            "completion_rate": completion_rate,
            "in_progress_tasks": len([t for t in tasks if t.status.value == "In Progress"]),
            "blocked_tasks": len([t for t in tasks if t.status.value == "Blocked"])
        }

