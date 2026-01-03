"""AI Project Manager for Engineering Teams."""
from .orchestrator import ProjectManagerOrchestrator
from .models import (
    Task,
    TeamMember,
    VelocityData,
    RiskPrediction,
    WorkloadRecommendation,
    DeliveryForecast,
    AgentResult
)

__version__ = "0.1.0"

__all__ = [
    "ProjectManagerOrchestrator",
    "Task",
    "TeamMember",
    "VelocityData",
    "RiskPrediction",
    "WorkloadRecommendation",
    "DeliveryForecast",
    "AgentResult"
]

