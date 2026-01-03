"""Delivery Forecast Agent."""
from typing import Dict, Any, List
import logging
from datetime import datetime, timedelta

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from models import AgentResult, DeliveryForecast, Task
from utils.temporal_reasoning import TemporalReasoner

logger = logging.getLogger(__name__)


class DeliveryForecastAgent(BaseAgent):
    """Provides accurate delivery predictions with explanations."""
    
    def __init__(self):
        """Initialize the Delivery Forecast Agent."""
        super().__init__("Delivery Forecast Agent")
        self.temporal_reasoner = TemporalReasoner()
    
    async def analyze(self, context: Dict[str, Any]) -> AgentResult:
        """Generate delivery forecast."""
        try:
            tasks = context.get("tasks", [])
            velocity_data = context.get("velocity_data", [])
            risk_predictions = context.get("risk_predictions", [])
            team_members = context.get("team_members", {})
            
            if not tasks:
                return self._create_empty_result("No tasks available for forecasting")
            
            # Calculate remaining work
            remaining_tasks = [t for t in tasks if t.status.value != "Done"]
            remaining_points = sum(t.story_points or 1.0 for t in remaining_tasks)
            
            # Calculate current velocity
            current_velocity = self._calculate_current_velocity(velocity_data)
            
            # Adjust for risk
            risk_adjusted_velocity = self._adjust_velocity_for_risk(
                current_velocity,
                risk_predictions
            )
            
            # Predict completion
            start_date = datetime.now()
            prediction = self.temporal_reasoner.predict_completion_date(
                remaining_points,
                risk_adjusted_velocity,
                start_date,
                confidence_level=0.8
            )
            
            # Gather factors
            factors = self._gather_forecast_factors(
                tasks,
                velocity_data,
                risk_predictions,
                team_members
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(
                tasks,
                risk_predictions,
                team_members,
                prediction
            )
            
            # Create forecast
            forecast = DeliveryForecast(
                project_id=context.get("project_id", "default"),
                forecasted_completion_date=prediction["base"],
                confidence=self._calculate_confidence(velocity_data, tasks),
                confidence_interval=(prediction["earliest"], prediction["latest"]),
                factors=factors,
                explanation=self._generate_explanation(
                    prediction,
                    factors,
                    remaining_points,
                    risk_adjusted_velocity
                ),
                recommendations=recommendations
            )
            
            # Prepare data
            analysis_data = {
                "forecast": forecast.dict(),
                "remaining_points": remaining_points,
                "current_velocity": current_velocity,
                "risk_adjusted_velocity": risk_adjusted_velocity,
                "days_to_completion": (prediction["base"] - start_date).days,
                "confidence_interval_days": (
                    (prediction["latest"] - prediction["earliest"]).days
                )
            }
            
            return self.format_result(
                analysis_data,
                forecast.confidence,
                forecast.explanation
            )
            
        except Exception as e:
            logger.error(f"Error in delivery forecasting: {e}")
            return self._create_error_result(str(e))
    
    def _calculate_current_velocity(
        self,
        velocity_data: List[Dict]
    ) -> float:
        """Calculate current velocity from historical data."""
        if not velocity_data:
            return 20.0  # Default velocity
        
        # Use last 3 sprints for current velocity
        recent = velocity_data[-3:] if len(velocity_data) >= 3 else velocity_data
        velocities = [v.get("completed_points", 0) for v in recent]
        
        return sum(velocities) / len(velocities) if velocities else 20.0
    
    def _adjust_velocity_for_risk(
        self,
        base_velocity: float,
        risk_predictions: List[Any]
    ) -> float:
        """Adjust velocity based on risk predictions."""
        if not risk_predictions:
            return base_velocity
        
        # Calculate average risk
        avg_risk = sum(
            getattr(r, "risk_score", 0.5) if hasattr(r, "risk_score") 
            else r.get("risk_score", 0.5) if isinstance(r, dict)
            else 0.5
            for r in risk_predictions
        ) / len(risk_predictions)
        
        # Reduce velocity based on risk (higher risk = lower velocity)
        adjustment_factor = 1.0 - (avg_risk * 0.2)  # Up to 20% reduction
        
        return base_velocity * adjustment_factor
    
    def _gather_forecast_factors(
        self,
        tasks: List[Task],
        velocity_data: List[Dict],
        risk_predictions: List[Any],
        team_members: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Gather factors affecting the forecast."""
        factors = {}
        
        # Velocity trend
        if velocity_data:
            trend_analysis = self.temporal_reasoner.calculate_velocity_trend(velocity_data)
            factors["velocity_trend"] = trend_analysis["trend"]
            factors["velocity_change_percent"] = trend_analysis["change_percent"]
        
        # Risk factors
        if risk_predictions:
            high_risk_count = sum(
                1 for r in risk_predictions
                if (hasattr(r, "risk_level") and r.risk_level in ["high", "critical"])
                or (isinstance(r, dict) and r.get("risk_level") in ["high", "critical"])
            )
            factors["high_risk_tasks"] = high_risk_count
            factors["total_risks"] = len(risk_predictions)
        
        # Team capacity
        if team_members:
            total_capacity = sum(m.capacity for m in team_members.values())
            total_workload = sum(m.current_workload for m in team_members.values())
            factors["team_capacity_utilization"] = total_workload / total_capacity if total_capacity > 0 else 0
            factors["team_size"] = len(team_members)
        
        # Task distribution
        factors["total_tasks"] = len(tasks)
        factors["completed_tasks"] = len([t for t in tasks if t.status.value == "Done"])
        factors["in_progress_tasks"] = len([t for t in tasks if t.status.value == "In Progress"])
        factors["blocked_tasks"] = len([t for t in tasks if t.status.value == "Blocked"])
        
        return factors
    
    def _generate_recommendations(
        self,
        tasks: List[Task],
        risk_predictions: List[Any],
        team_members: Dict[str, Any],
        prediction: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations to improve delivery."""
        recommendations = []
        
        # Check for blocked tasks
        blocked = [t for t in tasks if t.status.value == "Blocked"]
        if blocked:
            recommendations.append(
                f"Address {len(blocked)} blocked tasks to prevent delays"
            )
        
        # Check for high-risk tasks
        high_risk = [
            r for r in risk_predictions
            if (hasattr(r, "risk_level") and r.risk_level in ["high", "critical"])
            or (isinstance(r, dict) and r.get("risk_level") in ["high", "critical"])
        ]
        if high_risk:
            recommendations.append(
                f"Prioritize {len(high_risk)} high-risk tasks to mitigate delays"
            )
        
        # Check workload balance
        if team_members:
            overloaded = [
                m for m in team_members.values()
                if m.current_workload / m.capacity > 1.1
            ]
            if overloaded:
                recommendations.append(
                    f"Reallocate work from {len(overloaded)} overloaded team members"
                )
        
        # Check velocity trend
        if len(tasks) > 10:
            recommendations.append(
                "Monitor velocity trends and adjust forecasts accordingly"
            )
        
        if not recommendations:
            recommendations.append("Project is on track. Continue monitoring.")
        
        return recommendations
    
    def _calculate_confidence(
        self,
        velocity_data: List[Dict],
        tasks: List[Task]
    ) -> float:
        """Calculate confidence in the forecast."""
        confidence = 0.5  # Base confidence
        
        # More velocity data = higher confidence
        if len(velocity_data) >= 5:
            confidence += 0.2
        elif len(velocity_data) >= 3:
            confidence += 0.1
        
        # More tasks = higher confidence (more data points)
        if len(tasks) >= 20:
            confidence += 0.2
        elif len(tasks) >= 10:
            confidence += 0.1
        
        # Consistent velocity = higher confidence
        if velocity_data and len(velocity_data) >= 3:
            velocities = [v.get("completed_points", 0) for v in velocity_data[-3:]]
            if velocities:
                variance = sum((v - sum(velocities)/len(velocities))**2 for v in velocities) / len(velocities)
                if variance < 10:  # Low variance
                    confidence += 0.1
        
        return min(1.0, confidence)
    
    def _generate_explanation(
        self,
        prediction: Dict[str, datetime],
        factors: Dict[str, Any],
        remaining_points: float,
        velocity: float
    ) -> str:
        """Generate human-readable explanation."""
        base_date = prediction["base"]
        earliest = prediction["earliest"]
        latest = prediction["latest"]
        
        explanation = f"Delivery Forecast:\n\n"
        explanation += f"Forecasted Completion: {base_date.strftime('%Y-%m-%d')}\n"
        explanation += f"Confidence Interval: {earliest.strftime('%Y-%m-%d')} to {latest.strftime('%Y-%m-%d')}\n"
        explanation += f"Remaining Work: {remaining_points:.1f} story points\n"
        explanation += f"Adjusted Velocity: {velocity:.1f} points per sprint\n\n"
        
        # Add factor explanations
        if factors.get("velocity_trend"):
            trend = factors["velocity_trend"]
            change = factors.get("velocity_change_percent", 0)
            explanation += f"Velocity Trend: {trend.capitalize()} ({change:+.1f}%)\n"
        
        if factors.get("high_risk_tasks", 0) > 0:
            explanation += f"⚠️ High-Risk Tasks: {factors['high_risk_tasks']}\n"
        
        if factors.get("blocked_tasks", 0) > 0:
            explanation += f"🚫 Blocked Tasks: {factors['blocked_tasks']}\n"
        
        utilization = factors.get("team_capacity_utilization", 0)
        if utilization > 1.0:
            explanation += f"⚠️ Team Overcapacity: {utilization:.1%}\n"
        
        return explanation
    
    def _create_empty_result(self, reason: str) -> AgentResult:
        """Create result for empty data."""
        return self.format_result(
            {"error": reason},
            0.0,
            f"Delivery forecast could not be generated: {reason}"
        )
    
    def _create_error_result(self, error: str) -> AgentResult:
        """Create result for error case."""
        return self.format_result(
            {"error": error},
            0.0,
            f"Error during delivery forecasting: {error}"
        )

