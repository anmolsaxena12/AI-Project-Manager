"""Example usage of the AI Project Manager."""
import asyncio
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator import ProjectManagerOrchestrator


async def example_usage():
    """Example of how to use the AI Project Manager."""
    
    # Initialize the orchestrator
    orchestrator = ProjectManagerOrchestrator()
    
    # Run analysis on a project
    # Replace with your actual Jira project key and GitHub repositories
    results = await orchestrator.analyze_project(
        jira_project_key="PROJ",  # Your Jira project key
        github_repos=["your-org/your-repo"],  # List of GitHub repos
        project_id="my_project"
    )
    
    # Access results
    print("\n=== Velocity Analysis ===")
    velocity_result = results["results"]["velocity"]
    print(f"Trend: {velocity_result['data'].get('trend')}")
    print(f"Explanation: {velocity_result['explanation']}")
    
    print("\n=== Risk Prediction ===")
    risk_result = results["results"]["risk"]
    print(f"High Risk Tasks: {risk_result['data'].get('high_risk_tasks', 0)}")
    print(f"Explanation: {risk_result['explanation']}")
    
    print("\n=== Workload Balance ===")
    workload_result = results["results"]["workload"]
    print(f"Balance Score: {workload_result['data'].get('workload_balance_score', 0):.2f}")
    print(f"Explanation: {workload_result['explanation']}")
    
    print("\n=== Delivery Forecast ===")
    delivery_result = results["results"]["delivery"]
    forecast = delivery_result['data'].get('forecast', {})
    if forecast:
        print(f"Forecasted Completion: {forecast.get('forecasted_completion_date')}")
        print(f"Confidence: {forecast.get('confidence', 0):.2%}")
        print(f"Explanation: {forecast.get('explanation')}")
    
    print("\n=== Recommendations ===")
    for i, rec in enumerate(results.get("recommendations", []), 1):
        print(f"{i}. {rec}")
    
    print("\n=== Alerts ===")
    for alert in results.get("alerts", []):
        print(f"  {alert}")


if __name__ == "__main__":
    asyncio.run(example_usage())
