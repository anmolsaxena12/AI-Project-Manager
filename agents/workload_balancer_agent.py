"""Workload Balancer Agent."""
from typing import Dict, Any, List
import logging

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.base_agent import BaseAgent
from models import AgentResult, WorkloadRecommendation, TeamMember, Task

logger = logging.getLogger(__name__)


class WorkloadBalancerAgent(BaseAgent):
    """Optimizes resource allocation and prevents burnout."""
    
    def __init__(self):
        """Initialize the Workload Balancer Agent."""
        super().__init__("Workload Balancer Agent")
    
    async def analyze(self, context: Dict[str, Any]) -> AgentResult:
        """Analyze and balance workloads."""
        try:
            team_members = context.get("team_members", {})
            tasks = context.get("tasks", [])
            
            if not team_members:
                return self._create_empty_result("No team member data available")
            
            # Calculate current workload distribution
            workload_distribution = self._calculate_workload_distribution(team_members)
            
            # Identify overloaded and underloaded members
            overloaded = self._identify_overloaded(team_members)
            underloaded = self._identify_underloaded(team_members)
            
            # Calculate burnout risk
            burnout_risks = self._calculate_burnout_risk(team_members)
            
            # Generate reallocation recommendations
            recommendations = self._generate_recommendations(
                team_members,
                tasks,
                overloaded,
                underloaded
            )
            
            # Prepare data
            analysis_data = {
                "team_size": len(team_members),
                "workload_distribution": workload_distribution,
                "overloaded_members": [m.name for m in overloaded],
                "underloaded_members": [m.name for m in underloaded],
                "burnout_risks": {name: risk for name, risk in burnout_risks.items()},
                "recommendations": [r.dict() for r in recommendations],
                "workload_balance_score": self._calculate_balance_score(team_members),
                "average_workload": sum(m.current_workload for m in team_members.values()) / len(team_members) if team_members else 0
            }
            
            # Calculate confidence
            confidence = self._calculate_confidence(team_members, tasks)
            
            # Generate explanation
            explanation = self._generate_explanation(analysis_data)
            
            return self.format_result(analysis_data, confidence, explanation)
            
        except Exception as e:
            logger.error(f"Error in workload balancing: {e}")
            return self._create_error_result(str(e))
    
    def _calculate_workload_distribution(
        self,
        team_members: Dict[str, TeamMember]
    ) -> Dict[str, float]:
        """Calculate workload distribution across team."""
        return {
            name: member.current_workload / member.capacity if member.capacity > 0 else 0
            for name, member in team_members.items()
        }
    
    def _identify_overloaded(
        self,
        team_members: Dict[str, TeamMember],
        threshold: float = 1.1
    ) -> List[TeamMember]:
        """Identify overloaded team members."""
        return [
            member
            for member in team_members.values()
            if member.current_workload / member.capacity > threshold
        ]
    
    def _identify_underloaded(
        self,
        team_members: Dict[str, TeamMember],
        threshold: float = 0.7
    ) -> List[TeamMember]:
        """Identify underloaded team members."""
        return [
            member
            for member in team_members.values()
            if member.current_workload / member.capacity < threshold
        ]
    
    def _calculate_burnout_risk(
        self,
        team_members: Dict[str, TeamMember]
    ) -> Dict[str, float]:
        """Calculate burnout risk for each team member."""
        risks = {}
        
        for name, member in team_members.items():
            workload_ratio = member.current_workload / member.capacity if member.capacity > 0 else 0
            
            # Base risk from workload
            if workload_ratio > 1.2:
                base_risk = 0.8
            elif workload_ratio > 1.0:
                base_risk = 0.5
            elif workload_ratio > 0.9:
                base_risk = 0.3
            else:
                base_risk = 0.1
            
            # Increase risk based on number of active tasks
            task_factor = min(0.2, len(member.active_tasks) * 0.05)
            
            risks[name] = min(1.0, base_risk + task_factor)
            member.burnout_risk = risks[name]
        
        return risks
    
    def _generate_recommendations(
        self,
        team_members: Dict[str, TeamMember],
        tasks: List[Task],
        overloaded: List[TeamMember],
        underloaded: List[TeamMember]
    ) -> List[WorkloadRecommendation]:
        """Generate workload reallocation recommendations."""
        recommendations = []
        
        # Reallocate from overloaded to underloaded
        for overloaded_member in overloaded:
            if not underloaded:
                break
            
            # Find tasks that can be reallocated
            reallocatable_tasks = [
                task for task in tasks
                if task.assignee == overloaded_member.name
                and task.status.value in ["To Do", "In Progress"]
            ]
            
            if not reallocatable_tasks:
                continue
            
            # Sort by priority (larger tasks first)
            reallocatable_tasks.sort(key=lambda t: t.story_points or 0, reverse=True)
            
            # Calculate how much to reallocate
            excess_workload = overloaded_member.current_workload - overloaded_member.capacity
            reallocation_needed = excess_workload * 0.5  # Reallocate 50% of excess
            
            reallocation_tasks = []
            reallocated_points = 0.0
            
            for task in reallocatable_tasks:
                if reallocated_points >= reallocation_needed:
                    break
                
                task_points = task.story_points or 1.0
                if reallocated_points + task_points <= reallocation_needed * 1.2:  # Allow some buffer
                    reallocation_tasks.append(task.id)
                    reallocated_points += task_points
            
            if reallocation_tasks:
                # Find best target (most underloaded)
                target = min(underloaded, key=lambda m: m.current_workload / m.capacity)
                
                new_workload = overloaded_member.current_workload - reallocated_points
                target_new_workload = target.current_workload + reallocated_points
                
                # Calculate burnout risk reduction
                old_risk = overloaded_member.burnout_risk
                new_risk = self._estimate_burnout_risk(new_workload, overloaded_member.capacity)
                risk_reduction = old_risk - new_risk
                
                recommendations.append(WorkloadRecommendation(
                    team_member=overloaded_member.name,
                    current_workload=overloaded_member.current_workload,
                    recommended_workload=new_workload,
                    reallocation_tasks=reallocation_tasks,
                    reason=f"Reallocate {len(reallocation_tasks)} tasks to {target.name} to balance workload",
                    burnout_risk_reduction=risk_reduction
                ))
        
        return recommendations
    
    def _estimate_burnout_risk(self, workload: float, capacity: float) -> float:
        """Estimate burnout risk for given workload."""
        if capacity == 0:
            return 0.5
        
        ratio = workload / capacity
        if ratio > 1.2:
            return 0.8
        elif ratio > 1.0:
            return 0.5
        elif ratio > 0.9:
            return 0.3
        else:
            return 0.1
    
    def _calculate_balance_score(
        self,
        team_members: Dict[str, TeamMember]
    ) -> float:
        """Calculate overall workload balance score (0-1, higher is better)."""
        if not team_members:
            return 0.0
        
        workloads = [
            m.current_workload / m.capacity if m.capacity > 0 else 0
            for m in team_members.values()
        ]
        
        if not workloads:
            return 0.0
        
        avg_workload = sum(workloads) / len(workloads)
        
        # Calculate variance (lower variance = better balance)
        variance = sum((w - avg_workload) ** 2 for w in workloads) / len(workloads)
        
        # Convert to score (0-1)
        # Lower variance = higher score
        score = max(0.0, 1.0 - variance)
        
        return score
    
    def _calculate_confidence(
        self,
        team_members: Dict[str, TeamMember],
        tasks: List[Task]
    ) -> float:
        """Calculate confidence in workload analysis."""
        if not team_members:
            return 0.0
        
        # More team members = higher confidence
        team_factor = min(1.0, len(team_members) / 10)
        
        # More tasks = higher confidence
        task_factor = min(1.0, len(tasks) / 50)
        
        return (team_factor * 0.6 + task_factor * 0.4)
    
    def _generate_explanation(self, data: Dict[str, Any]) -> str:
        """Generate human-readable explanation."""
        balance_score = data["workload_balance_score"]
        overloaded = data["overloaded_members"]
        underloaded = data["underloaded_members"]
        recommendations = data["recommendations"]
        
        explanation = f"Workload Balance Analysis:\n\n"
        explanation += f"Balance Score: {balance_score:.2f} (1.0 = perfectly balanced)\n"
        explanation += f"Overloaded Members: {len(overloaded)}\n"
        explanation += f"Underloaded Members: {len(underloaded)}\n\n"
        
        if overloaded:
            explanation += f"⚠️ Overloaded: {', '.join(overloaded)}\n"
        
        if underloaded:
            explanation += f"📉 Underloaded: {', '.join(underloaded)}\n"
        
        if recommendations:
            explanation += f"\nRecommendations:\n"
            for i, rec in enumerate(recommendations[:3], 1):
                explanation += f"{i}. {rec['reason']}\n"
                explanation += f"   Burnout risk reduction: {rec['burnout_risk_reduction']:.2f}\n"
        
        if balance_score < 0.7:
            explanation += "\n⚠️ Action Required: Workload imbalance detected. Consider reallocation."
        
        return explanation
    
    def _create_empty_result(self, reason: str) -> AgentResult:
        """Create result for empty data."""
        return self.format_result(
            {"error": reason},
            0.0,
            f"Workload balancing could not be performed: {reason}"
        )
    
    def _create_error_result(self, error: str) -> AgentResult:
        """Create result for error case."""
        return self.format_result(
            {"error": error},
            0.0,
            f"Error during workload balancing: {error}"
        )

