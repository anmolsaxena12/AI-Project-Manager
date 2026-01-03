"""Multi-agent orchestration layer."""
from typing import Dict, Any, List
import asyncio
import logging
from datetime import datetime

# LangGraph import (optional - using simple async orchestration for now)
# from langgraph.graph import StateGraph, END

from agents import (
    VelocityAnalysisAgent,
    RiskPredictorAgent,
    WorkloadBalancerAgent,
    DeliveryForecastAgent
)
from data_connectors import JiraConnector, GitHubConnector
from utils import DataFusion, TemporalReasoner
from models import AgentResult

logger = logging.getLogger(__name__)


class AgentState:
    """State shared between agents."""
    def __init__(self):
        self.tasks: List[Any] = []
        self.velocity_data: List[Dict] = []
        self.team_members: Dict[str, Any] = {}
        self.project_id: str = ""
        self.results: Dict[str, AgentResult] = {}
        self.context: Dict[str, Any] = {}


class ProjectManagerOrchestrator:
    """Orchestrates multi-agent project management analysis."""
    
    def __init__(self):
        """Initialize the orchestrator."""
        self.velocity_agent = VelocityAnalysisAgent()
        self.risk_agent = RiskPredictorAgent()
        self.workload_agent = WorkloadBalancerAgent()
        self.delivery_agent = DeliveryForecastAgent()
        
        self.jira_connector = JiraConnector()
        self.github_connector = GitHubConnector()
        self.data_fusion = DataFusion()
        
        logger.info("Initialized Project Manager Orchestrator")
    
    async def analyze_project(
        self,
        jira_project_key: str = None,
        github_repos: List[str] = None,
        project_id: str = "default"
    ) -> Dict[str, Any]:
        """Run complete project analysis with all agents."""
        try:
            logger.info(f"Starting project analysis for {project_id}")
            
            # Step 1: Gather data
            state = await self._gather_data(
                jira_project_key,
                github_repos,
                project_id
            )
            
            # Step 2: Run agents in parallel where possible
            agent_tasks = [
                self._run_velocity_analysis(state),
                self._run_risk_prediction(state),
                self._run_workload_balancing(state),
            ]
            
            # Run first batch of agents
            velocity_result, risk_result, workload_result = await asyncio.gather(*agent_tasks)
            
            state.results["velocity"] = velocity_result
            state.results["risk"] = risk_result
            state.results["workload"] = workload_result
            
            # Step 3: Run delivery forecast (depends on risk predictions)
            state.context["risk_predictions"] = risk_result.data.get("risk_predictions", [])
            delivery_result = await self._run_delivery_forecast(state)
            state.results["delivery"] = delivery_result
            
            # Step 4: Compile final report
            report = self._compile_report(state)
            
            logger.info(f"Completed project analysis for {project_id}")
            return report
            
        except Exception as e:
            logger.error(f"Error in project analysis: {e}")
            raise
    
    async def _gather_data(
        self,
        jira_project_key: str = None,
        github_repos: List[str] = None,
        project_id: str = "default"
    ) -> AgentState:
        """Gather data from all sources."""
        state = AgentState()
        state.project_id = project_id
        
        # Gather Jira data
        jira_tasks = []
        velocity_data = []
        
        if jira_project_key:
            try:
                jira_tasks = self.jira_connector.get_project_tasks(jira_project_key)
                # Fetch velocity data (simplified - would need board/sprint IDs)
                # velocity_data = await self._fetch_velocity_data(jira_project_key)
            except Exception as e:
                logger.warning(f"Error fetching Jira data: {e}")
        
        # Gather GitHub data
        github_tasks = []
        if github_repos:
            try:
                for repo in github_repos:
                    repo_tasks = self.github_connector.get_repo_issues(repo)
                    github_tasks.extend(repo_tasks)
            except Exception as e:
                logger.warning(f"Error fetching GitHub data: {e}")
        
        # Merge tasks
        state.tasks = self.data_fusion.merge_tasks(jira_tasks, github_tasks)
        
        # Aggregate team workload
        state.team_members = self.data_fusion.aggregate_team_workload(state.tasks)
        
        # Build context for agents
        state.context = {
            "tasks": state.tasks,
            "velocity_data": velocity_data,
            "team_members": state.team_members,
            "project_id": project_id
        }
        
        logger.info(f"Gathered {len(state.tasks)} tasks from {len(jira_tasks)} Jira + {len(github_tasks)} GitHub")
        
        return state
    
    async def _run_velocity_analysis(self, state: AgentState) -> AgentResult:
        """Run velocity analysis agent."""
        try:
            result = await self.velocity_agent.analyze(state.context)
            return result
        except Exception as e:
            logger.error(f"Error in velocity analysis: {e}")
            return AgentResult(
                agent_name="Velocity Analysis Agent",
                timestamp=datetime.now(),
                data={"error": str(e)},
                confidence=0.0,
                explanation=f"Error: {str(e)}"
            )
    
    async def _run_risk_prediction(self, state: AgentState) -> AgentResult:
        """Run risk prediction agent."""
        try:
            result = await self.risk_agent.analyze(state.context)
            return result
        except Exception as e:
            logger.error(f"Error in risk prediction: {e}")
            return AgentResult(
                agent_name="Risk Predictor Agent",
                timestamp=datetime.now(),
                data={"error": str(e)},
                confidence=0.0,
                explanation=f"Error: {str(e)}"
            )
    
    async def _run_workload_balancing(self, state: AgentState) -> AgentResult:
        """Run workload balancing agent."""
        try:
            result = await self.workload_agent.analyze(state.context)
            return result
        except Exception as e:
            logger.error(f"Error in workload balancing: {e}")
            return AgentResult(
                agent_name="Workload Balancer Agent",
                timestamp=datetime.now(),
                data={"error": str(e)},
                confidence=0.0,
                explanation=f"Error: {str(e)}"
            )
    
    async def _run_delivery_forecast(self, state: AgentState) -> AgentResult:
        """Run delivery forecast agent."""
        try:
            # Add previous results to context
            if "velocity" in state.results:
                state.context["velocity_analysis"] = state.results["velocity"].data
            
            result = await self.delivery_agent.analyze(state.context)
            return result
        except Exception as e:
            logger.error(f"Error in delivery forecast: {e}")
            return AgentResult(
                agent_name="Delivery Forecast Agent",
                timestamp=datetime.now(),
                data={"error": str(e)},
                confidence=0.0,
                explanation=f"Error: {str(e)}"
            )
    
    def _compile_report(self, state: AgentState) -> Dict[str, Any]:
        """Compile final analysis report."""
        report = {
            "project_id": state.project_id,
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tasks": len(state.tasks),
                "team_size": len(state.team_members),
                "agents_executed": len(state.results)
            },
            "results": {
                name: {
                    "agent": result.agent_name,
                    "confidence": result.confidence,
                    "explanation": result.explanation,
                    "data": result.data
                }
                for name, result in state.results.items()
            },
            "recommendations": self._extract_recommendations(state.results),
            "alerts": self._extract_alerts(state.results)
        }
        
        return report
    
    def _extract_recommendations(self, results: Dict[str, AgentResult]) -> List[str]:
        """Extract recommendations from all agent results."""
        recommendations = []
        
        # From workload balancer
        if "workload" in results:
            workload_data = results["workload"].data
            if "recommendations" in workload_data:
                for rec in workload_data["recommendations"]:
                    if isinstance(rec, dict) and "reason" in rec:
                        recommendations.append(rec["reason"])
        
        # From delivery forecast
        if "delivery" in results:
            delivery_data = results["delivery"].data
            if "forecast" in delivery_data and "recommendations" in delivery_data["forecast"]:
                recommendations.extend(delivery_data["forecast"]["recommendations"])
        
        return recommendations
    
    def _extract_alerts(self, results: Dict[str, AgentResult]) -> List[str]:
        """Extract alerts from agent results."""
        alerts = []
        
        # Risk alerts
        if "risk" in results:
            risk_data = results["risk"].data
            if risk_data.get("project_risk_level") in ["high", "critical"]:
                alerts.append(
                    f"⚠️ High project risk detected: {risk_data.get('project_risk_level', 'unknown')}"
                )
        
        # Workload alerts
        if "workload" in results:
            workload_data = results["workload"].data
            if workload_data.get("overloaded_members"):
                alerts.append(
                    f"⚠️ {len(workload_data['overloaded_members'])} team members are overloaded"
                )
        
        # Velocity alerts
        if "velocity" in results:
            velocity_data = results["velocity"].data
            if velocity_data.get("trend") == "decreasing":
                alerts.append("⚠️ Team velocity is decreasing")
        
        return alerts

