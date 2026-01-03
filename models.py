"""Data models for the AI Project Manager."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    """Task status enumeration."""
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    IN_REVIEW = "In Review"
    DONE = "Done"
    BLOCKED = "Blocked"


class RiskLevel(str, Enum):
    """Risk level enumeration."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Task(BaseModel):
    """Represents a task from Jira or GitHub."""
    id: str
    title: str
    description: Optional[str] = None
    status: TaskStatus
    assignee: Optional[str] = None
    story_points: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    due_date: Optional[datetime] = None
    labels: List[str] = Field(default_factory=list)
    source: str  # "jira" or "github"


class TeamMember(BaseModel):
    """Represents a team member."""
    name: str
    email: str
    current_workload: float = 0.0  # Story points or hours
    capacity: float = 40.0  # Story points or hours per sprint
    active_tasks: List[str] = Field(default_factory=list)
    burnout_risk: float = 0.0  # 0.0 to 1.0


class VelocityData(BaseModel):
    """Velocity analysis data."""
    sprint_id: str
    sprint_name: str
    start_date: datetime
    end_date: datetime
    planned_points: float
    completed_points: float
    team_members: List[str]
    velocity_trend: str  # "increasing", "decreasing", "stable"
    velocity_change_percent: float


class RiskPrediction(BaseModel):
    """Risk prediction for a task or project."""
    task_id: str
    risk_level: RiskLevel
    risk_score: float  # 0.0 to 1.0
    predicted_delay_days: Optional[float] = None
    risk_factors: List[str] = Field(default_factory=list)
    confidence: float = 0.0  # 0.0 to 1.0
    explanation: str


class WorkloadRecommendation(BaseModel):
    """Workload balancing recommendation."""
    team_member: str
    current_workload: float
    recommended_workload: float
    reallocation_tasks: List[str] = Field(default_factory=list)
    reason: str
    burnout_risk_reduction: float


class DeliveryForecast(BaseModel):
    """Delivery forecast with explanation."""
    project_id: str
    forecasted_completion_date: datetime
    confidence: float  # 0.0 to 1.0
    confidence_interval: Tuple[datetime, datetime]  # (earliest, latest)
    factors: Dict[str, Any] = Field(default_factory=dict)
    explanation: str
    recommendations: List[str] = Field(default_factory=list)


class AgentResult(BaseModel):
    """Result from an agent execution."""
    agent_name: str
    timestamp: datetime
    data: Dict[str, Any]
    confidence: float
    explanation: str

