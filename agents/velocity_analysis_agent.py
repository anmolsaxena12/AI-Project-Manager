"""Velocity Analysis Agent."""
from typing import Dict, Any, List
import logging

from langchain.prompts import ChatPromptTemplate

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from models import AgentResult, VelocityData
from utils.temporal_reasoning import TemporalReasoner

logger = logging.getLogger(__name__)


class VelocityAnalysisAgent(BaseAgent):
    """Analyzes team velocity patterns and trends."""
    
    def __init__(self):
        """Initialize the Velocity Analysis Agent."""
        super().__init__("Velocity Analysis Agent")
        self.temporal_reasoner = TemporalReasoner()
    
    async def analyze(self, context: Dict[str, Any]) -> AgentResult:
        """Analyze velocity data."""
        try:
            velocity_data = context.get("velocity_data", [])
            tasks = context.get("tasks", [])
            
            if not velocity_data:
                return self._create_empty_result("No velocity data available")
            
            # Calculate velocity trend
            trend_analysis = self.temporal_reasoner.calculate_velocity_trend(velocity_data)
            
            # Analyze patterns
            patterns = self.temporal_reasoner.identify_temporal_patterns(tasks)
            
            # Calculate statistics
            recent_velocities = [v.get("completed_points", 0) for v in velocity_data[-3:]]
            avg_velocity = sum(recent_velocities) / len(recent_velocities) if recent_velocities else 0
            
            # Identify anomalies
            anomalies = self._detect_anomalies(velocity_data)
            
            # Prepare data
            analysis_data = {
                "trend": trend_analysis["trend"],
                "change_percent": trend_analysis["change_percent"],
                "average_velocity": avg_velocity,
                "recent_velocity": trend_analysis["recent_velocity"],
                "previous_velocity": trend_analysis["previous_velocity"],
                "weekly_pattern": patterns.get("weekly_pattern", {}),
                "monthly_pattern": patterns.get("monthly_pattern", {}),
                "anomalies": anomalies,
                "velocity_history": velocity_data[-10:]  # Last 10 sprints
            }
            
            # Calculate confidence
            confidence = self._calculate_confidence(velocity_data)
            
            # Generate explanation
            explanation = self._generate_explanation(analysis_data)
            
            return self.format_result(analysis_data, confidence, explanation)
            
        except Exception as e:
            logger.error(f"Error in velocity analysis: {e}")
            return self._create_error_result(str(e))
    
    def _detect_anomalies(self, velocity_data: List[Dict]) -> List[Dict]:
        """Detect anomalies in velocity data."""
        if len(velocity_data) < 3:
            return []
        
        velocities = [v.get("completed_points", 0) for v in velocity_data]
        mean_velocity = sum(velocities) / len(velocities)
        std_velocity = (sum((v - mean_velocity) ** 2 for v in velocities) / len(velocities)) ** 0.5
        
        anomalies = []
        for i, v in enumerate(velocities):
            if abs(v - mean_velocity) > 2 * std_velocity:
                anomalies.append({
                    "sprint_id": velocity_data[i].get("sprint_id", ""),
                    "velocity": v,
                    "deviation": v - mean_velocity,
                    "severity": "high" if abs(v - mean_velocity) > 3 * std_velocity else "medium"
                })
        
        return anomalies
    
    def _calculate_confidence(self, velocity_data: List[Dict]) -> float:
        """Calculate confidence in velocity analysis."""
        if len(velocity_data) < 3:
            return 0.5
        
        # More data points = higher confidence
        data_points_factor = min(1.0, len(velocity_data) / 10)
        
        # Consistency = higher confidence
        velocities = [v.get("completed_points", 0) for v in velocity_data]
        if len(velocities) > 1:
            variance = sum((v - sum(velocities)/len(velocities))**2 for v in velocities) / len(velocities)
            consistency_factor = max(0.0, 1.0 - (variance / 100))
        else:
            consistency_factor = 0.5
        
        return (data_points_factor * 0.6 + consistency_factor * 0.4)
    
    def _generate_explanation(self, data: Dict[str, Any]) -> str:
        """Generate human-readable explanation."""
        trend = data["trend"]
        change = data["change_percent"]
        avg_vel = data["average_velocity"]
        
        explanation = f"Velocity Analysis Results:\n\n"
        explanation += f"Current Trend: {trend.capitalize()}\n"
        explanation += f"Velocity Change: {change:.1f}%\n"
        explanation += f"Average Velocity: {avg_vel:.1f} story points per sprint\n"
        
        if data.get("anomalies"):
            explanation += f"\nDetected {len(data['anomalies'])} velocity anomalies that may require attention.\n"
        
        if trend == "decreasing":
            explanation += "\n⚠️ Warning: Velocity is decreasing. Consider investigating blockers or team capacity issues."
        elif trend == "increasing":
            explanation += "\n✅ Positive: Velocity is increasing, indicating improved team performance."
        else:
            explanation += "\n📊 Stable: Velocity is consistent, which is good for planning."
        
        return explanation
    
    def _create_empty_result(self, reason: str) -> AgentResult:
        """Create result for empty data."""
        return self.format_result(
            {"error": reason},
            0.0,
            f"Velocity analysis could not be performed: {reason}"
        )
    
    def _create_error_result(self, error: str) -> AgentResult:
        """Create result for error case."""
        return self.format_result(
            {"error": error},
            0.0,
            f"Error during velocity analysis: {error}"
        )

