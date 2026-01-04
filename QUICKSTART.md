# Quick Start Guide

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   ```bash
   cp env.example .env
   # Edit .env with your credentials
   ```
   
   Or create `.env` manually with the following variables:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   JIRA_SERVER=https://your-domain.atlassian.net
   JIRA_EMAIL=your_email@example.com
   JIRA_API_TOKEN=your_jira_api_token
   GITHUB_TOKEN=your_github_personal_access_token
   GITHUB_ORG=your_organization
   LOG_LEVEL=INFO
   MAX_CONCURRENT_AGENTS=4
   ```

3. **Configure your credentials:**
   - `GEMINI_API_KEY`: Your Google Gemini API key (get it from https://makersuite.google.com/app/apikey)
   - `JIRA_SERVER`: Your Jira instance URL (e.g., https://your-domain.atlassian.net)
   - `JIRA_EMAIL`: Your Jira email
   - `JIRA_API_TOKEN`: Your Jira API token (create at https://id.atlassian.com/manage-profile/security/api-tokens)
   - `GITHUB_TOKEN`: Your GitHub personal access token
   - `GITHUB_ORG`: (Optional) Your GitHub organization

## Usage

### Basic Usage

```python
import asyncio
from orchestrator import ProjectManagerOrchestrator

async def main():
    orchestrator = ProjectManagerOrchestrator()
    
    results = await orchestrator.analyze_project(
        jira_project_key="PROJ",
        github_repos=["org/repo1", "org/repo2"],
        project_id="my_project"
    )
    
    print(results)

asyncio.run(main())
```

### Running the Main Application

```bash
python main.py
```

### Running the Example

```bash
python example.py
```

## Features

### 1. Velocity Analysis Agent
- Analyzes team velocity trends
- Identifies velocity anomalies
- Provides velocity predictions

### 2. Risk Predictor Agent
- Predicts project delays
- Identifies high-risk tasks
- Calculates risk scores with explanations

### 3. Workload Balancer Agent
- Optimizes resource allocation
- Prevents team member burnout
- Provides reallocation recommendations

### 4. Delivery Forecast Agent
- Predicts project completion dates
- Provides confidence intervals
- Explains forecast factors

## Output

The system generates a comprehensive report with:
- **Summary**: Total tasks, team size, agents executed
- **Results**: Detailed analysis from each agent
- **Recommendations**: Actionable recommendations
- **Alerts**: Important warnings and alerts

Results are saved to `analysis_report.json` and displayed in the console.

## Troubleshooting

### Import Errors
If you encounter import errors, make sure you're running from the project root directory and all dependencies are installed.

### API Connection Issues
- Verify your API tokens are correct
- Check network connectivity
- Ensure Jira/GitHub permissions are set correctly

### Missing Data
The system works with minimal data, but more historical data improves accuracy:
- At least 3 sprints of velocity data for best results
- Task assignments and story points improve workload analysis
- Historical completion data improves forecasts

