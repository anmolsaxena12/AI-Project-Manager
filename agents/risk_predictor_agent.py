"""Risk Predictor Agent."""
from typing import Dict, Any, List
import logging
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from models import AgentResult, RiskPrediction, RiskLevel, Task
from utils.temporal_reasoning import TemporalReasoner

logger = logging.getLogger(__name__)


class RiskPredictorAgent(BaseAgent):
    """Predicts project delays and identifies at-risk tasks."""
    
    def __init__(self):
        """Initialize the Risk Predictor Agent."""
        super().__init__("Risk Predictor Agent")
        self.temporal_reasoner = TemporalReasoner()
    
    async def analyze(self, context: Dict[str, Any]) -> AgentResult:
        """Analyze risks and predict delays."""
        try:
            tasks = context.get("tasks", [])
            velocity_data = context.get("velocity_data", [])
            team_members = context.get("team_members", {})
            
            if not tasks:
                return self._create_empty_result("No tasks available for risk analysis")
            
            # Analyze each task for risk
            risk_predictions = []
            for task in tasks:
                risk = self._assess_task_risk(task, velocity_data, team_members)
                risk_predictions.append(risk)
            
            # Aggregate risk metrics
            high_risk_tasks = [r for r in risk_predictions if r.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]]
            total_predicted_delay = sum(r.predicted_delay_days or 0 for r in risk_predictions)
            
            # Calculate project-level risk
            project_risk = self._calculate_project_risk(risk_predictions, velocity_data)
            
            # Prepare data
            analysis_data = {
                "total_tasks": len(tasks),
                "high_risk_tasks": len(high_risk_tasks),
                "risk_predictions": [r.dict() for r in risk_predictions],
                "project_risk_score": project_risk["score"],
                "project_risk_level": project_risk["level"],
                "total_predicted_delay_days": total_predicted_delay,
                "top_risks": sorted(
                    risk_predictions,
                    key=lambda x: x.risk_score,
                    reverse=True
                )[:5]
            }
            
            # Calculate confidence
            confidence = self._calculate_confidence(risk_predictions, velocity_data)
            
            # Generate explanation
            explanation = self._generate_explanation(analysis_data)
            
            return self.format_result(analysis_data, confidence, explanation)
            
        except Exception as e:
            logger.error(f"Error in risk prediction: {e}")
            return self._create_error_result(str(e))
    
    def _assess_task_risk(
        self,
        task: Task,
        velocity_data: List[Dict],
        team_members: Dict[str, Any]
    ) -> RiskPrediction:
        """Assess risk for a single task."""
        risk_factors = []
        risk_score = 0.0
        
        # Aging risk
        current_date = datetime.now()
        aging_risk = self.temporal_reasoner.calculate_aging_risk(
            task.created_at,
            current_date,
            estimated_duration_days=5.0
        )
        if aging_risk > 0.5:
            risk_factors.append("Task is aging beyond estimated duration")
            risk_score += aging_risk * 0.3
        
        # Status risk
        if task.status.value == "Blocked":
            risk_factors.append("Task is blocked")
            risk_score += 0.4
        elif task.status.value == "In Progress":
            # Check how long it's been in progress
            days_in_progress = (current_date - task.updated_at).days
            if days_in_progress > 7:
                risk_factors.append(f"Task has been in progress for {days_in_progress} days")
                risk_score += min(0.3, days_in_progress / 30)
        
        # Assignee workload risk
        if task.assignee and task.assignee in team_members:
            member = team_members[task.assignee]
            workload_ratio = member.current_workload / member.capacity if member.capacity > 0 else 0
            if workload_ratio > 1.2:
                risk_factors.append(f"Assignee is overloaded ({workload_ratio:.1f}x capacity)")
                risk_score += 0.2
        
        # Story points risk
        if task.story_points and task.story_points > 8:
            risk_factors.append("Large story size (high complexity)")
            risk_score += 0.1
        
        # Due date risk
        if task.due_date:
            days_until_due = (task.due_date - current_date).days
            if days_until_due < 0:
                risk_factors.append("Task is past due date")
                risk_score += 0.5
            elif days_until_due < 3:
                risk_factors.append("Task is approaching due date")
                risk_score += 0.2
        
        # Normalize risk score
        risk_score = min(1.0, risk_score)
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = RiskLevel.CRITICAL
        elif risk_score >= 0.5:
            risk_level = RiskLevel.HIGH
        elif risk_score >= 0.3:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW
        
        # Predict delay
        predicted_delay = None
        if risk_score > 0.3:
            # Estimate delay based on risk factors
            base_delay = task.story_points or 1.0
            predicted_delay = base_delay * risk_score * 2  # Days
        
        # Generate explanation
        explanation = f"Task {task.id}: {risk_level.value.upper()} risk"
        if risk_factors:
            explanation += f" due to: {', '.join(risk_factors[:3])}"
        
        return RiskPrediction(
            task_id=task.id,
            risk_level=risk_level,
            risk_score=risk_score,
            predicted_delay_days=predicted_delay,
            risk_factors=risk_factors,
            confidence=0.7,  # Could be improved with ML model
            explanation=explanation
        )
    
    def _calculate_project_risk(
        self,
        risk_predictions: List[RiskPrediction],
        velocity_data: List[Dict]
    ) -> Dict[str, Any]:
        """Calculate overall project risk."""
        if not risk_predictions:
            return {"score": 0.0, "level": RiskLevel.LOW}
        
        avg_risk = sum(r.risk_score for r in risk_predictions) / len(risk_predictions)
        high_risk_ratio = len([r for r in risk_predictions if r.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]]) / len(risk_predictions)
        
        # Combine metrics
        project_score = (avg_risk * 0.6 + high_risk_ratio * 0.4)
        
        if project_score >= 0.7:
            level = RiskLevel.CRITICAL
        elif project_score >= 0.5:
            level = RiskLevel.HIGH
        elif project_score >= 0.3:
            level = RiskLevel.MEDIUM
        else:
            level = RiskLevel.LOW
        
        return {"score": project_score, "level": level}
    
    def _calculate_confidence(
        self,
        risk_predictions: List[RiskPrediction],
        velocity_data: List[Dict]
    ) -> float:
        """Calculate confidence in risk predictions."""
        if not risk_predictions:
            return 0.0
        
        # More historical data = higher confidence
        historical_factor = min(1.0, len(velocity_data) / 10)
        
        # More tasks analyzed = higher confidence
        task_factor = min(1.0, len(risk_predictions) / 20)
        
        return (historical_factor * 0.5 + task_factor * 0.5)
    
    def _generate_explanation(self, data: Dict[str, Any]) -> str:
        """Generate human-readable explanation."""
        project_risk = data["project_risk_level"]
        high_risk_count = data["high_risk_tasks"]
        total_tasks = data["total_tasks"]
        delay_days = data["total_predicted_delay_days"]
        
        explanation = f"Risk Assessment Results:\n\n"
        explanation += f"Project Risk Level: {project_risk.value.upper()}\n"
        explanation += f"High/Critical Risk Tasks: {high_risk_count} out of {total_tasks}\n"
        explanation += f"Total Predicted Delay: {delay_days:.1f} days\n\n"
        
        if high_risk_count > 0:
            explanation += "Top Risk Factors:\n"
            for i, risk in enumerate(data["top_risks"][:3], 1):
                explanation += f"{i}. {risk.explanation}\n"
        
        if project_risk in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            explanation += "\n⚠️ Action Required: Immediate attention needed for high-risk tasks."
        
        return explanation
    
    def _create_empty_result(self, reason: str) -> AgentResult:
        """Create result for empty data."""
        return self.format_result(
            {"error": reason},
            0.0,
            f"Risk prediction could not be performed: {reason}"
        )
    
    def _create_error_result(self, error: str) -> AgentResult:
        """Create result for error case."""
        return self.format_result(
            {"error": error},
            0.0,
            f"Error during risk prediction: {error}"
        )

