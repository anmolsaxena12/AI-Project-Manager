# AI Project Manager for Engineering Teams

An intelligent multi-agent system that tracks Jira/GitHub, predicts delays, reallocates resources, and prevents burnout.

## Features

- **Velocity Analysis Agent**: Analyzes team velocity patterns and identifies trends
- **Risk Predictor Agent**: Predicts project delays and identifies at-risk tasks
- **Workload Balancer**: Optimizes resource allocation and prevents burnout
- **Delivery Forecast Agent**: Provides accurate delivery predictions with explanations

## Architecture

The system uses a multi-agent architecture where specialized agents work together:

```
┌─────────────────────────────────────────┐
│         Orchestration Layer             │
└─────────────────────────────────────────┘
         │
    ┌────┴────┬──────────┬──────────────┐
    │         │          │              │
┌───▼───┐ ┌──▼───┐ ┌────▼────┐ ┌───────▼──────┐
│Velocity│ │Risk  │ │Workload │ │   Delivery   │
│Analysis│ │Predict│ │Balancer │ │   Forecast   │
└───┬───┘ └──┬───┘ └────┬────┘ └───────┬──────┘
    │        │          │              │
    └────────┴──────────┴──────────────┘
              │
    ┌─────────▼──────────┐
    │  Data Connectors   │
    │  (Jira/GitHub)     │
    └────────────────────┘
```

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `env.example` to `.env` and fill in your credentials:
   ```bash
   cp env.example .env
   ```
4. Run the application:
   ```bash
   python main.py
   ```

## Configuration

Configure your Jira and GitHub credentials in `.env`:

- `JIRA_SERVER`: Your Jira instance URL
- `JIRA_EMAIL`: Your Jira email
- `JIRA_API_TOKEN`: Your Jira API token
- `GITHUB_TOKEN`: Your GitHub personal access token
- `GEMINI_API_KEY`: Your Google Gemini API key (get it from https://makersuite.google.com/app/apikey)

## Usage

```python
from ai_project_manager import ProjectManager

manager = ProjectManager()
results = await manager.analyze_project(
    jira_project_key="PROJ",
    github_repos=["org/repo1", "org/repo2"]
)
```

## Agents

### Velocity Analysis Agent
Analyzes historical velocity data to identify patterns, trends, and anomalies.

### Risk Predictor Agent
Uses machine learning to predict delays and identify high-risk tasks.

### Workload Balancer
Optimizes team workload distribution and prevents burnout.

### Delivery Forecast Agent
Provides accurate delivery predictions with detailed explanations.

