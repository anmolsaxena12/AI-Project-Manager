"""Setup file for AI Project Manager package."""
from setuptools import setup, find_packages

setup(
    name="ai-project-manager",
    version="0.1.0",
    description="AI Project Manager for Engineering Teams - Multi-agent system",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "langchain>=0.1.0",
        "langchain-google-genai>=0.0.6",
        "google-generativeai>=0.3.0",
        "langgraph>=0.0.20",
        "pydantic>=2.5.0",
        "python-dotenv>=1.0.0",
        "jira>=3.5.0",
        "PyGithub>=2.1.1",
        "requests>=2.31.0",
        "pandas>=2.1.0",
        "numpy>=1.26.0",
        "scikit-learn>=1.3.0",
        "statsmodels>=0.14.0",
        "pytz>=2023.3",
        "python-dateutil>=2.8.2",
        "aiohttp>=3.9.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "pydantic-settings>=2.1.0",
        "python-json-logger>=2.0.7",
        "rich>=13.7.0",
    ],
    python_requires=">=3.8",
)

