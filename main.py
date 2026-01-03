"""Main application entry point."""
import asyncio
import logging
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from orchestrator import ProjectManagerOrchestrator
from config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
console = Console()


async def main():
    """Main application function."""
    console.print(Panel.fit(
        "[bold blue]AI Project Manager for Engineering Teams[/bold blue]\n"
        "Multi-Agent System for Project Analysis",
        border_style="blue"
    ))
    
    # Initialize orchestrator
    orchestrator = ProjectManagerOrchestrator()
    
    # Example usage - replace with actual project keys/repos
    console.print("\n[cyan]Starting project analysis...[/cyan]\n")
    
    try:
        # Run analysis
        # Note: Replace these with your actual Jira project key and GitHub repos
        results = await orchestrator.analyze_project(
            jira_project_key=None,  # e.g., "PROJ"
            github_repos=None,  # e.g., ["org/repo1", "org/repo2"]
            project_id="example_project"
        )
        
        # Display results
        display_results(results)
        
        # Optionally save to file
        with open("analysis_report.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        console.print("\n[green]✓ Analysis complete! Report saved to analysis_report.json[/green]")
        
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        logger.exception("Error in main execution")


def display_results(results: dict):
    """Display analysis results in a formatted table."""
    console.print("\n[bold]Analysis Results[/bold]\n")
    
    # Summary table
    summary_table = Table(title="Summary")
    summary_table.add_column("Metric", style="cyan")
    summary_table.add_column("Value", style="magenta")
    
    summary = results.get("summary", {})
    summary_table.add_row("Total Tasks", str(summary.get("total_tasks", 0)))
    summary_table.add_row("Team Size", str(summary.get("team_size", 0)))
    summary_table.add_row("Agents Executed", str(summary.get("agents_executed", 0)))
    
    console.print(summary_table)
    
    # Agent results
    console.print("\n[bold]Agent Results[/bold]\n")
    
    agent_results = results.get("results", {})
    for agent_name, result in agent_results.items():
        console.print(Panel(
            f"[bold]{result['agent']}[/bold]\n\n"
            f"Confidence: {result['confidence']:.2%}\n\n"
            f"{result['explanation']}",
            title=agent_name.upper(),
            border_style="green"
        ))
    
    # Recommendations
    recommendations = results.get("recommendations", [])
    if recommendations:
        console.print("\n[bold]Recommendations[/bold]\n")
        for i, rec in enumerate(recommendations, 1):
            console.print(f"{i}. {rec}")
    
    # Alerts
    alerts = results.get("alerts", [])
    if alerts:
        console.print("\n[bold red]Alerts[/bold red]\n")
        for alert in alerts:
            console.print(f"  {alert}")


if __name__ == "__main__":
    asyncio.run(main())

