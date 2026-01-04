"""Base agent class."""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from datetime import datetime
import logging

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
import google.generativeai as genai

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import AgentResult
from config import settings

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents."""
    
    def __init__(self, name: str, model_name: str = "gemini-pro"):
        """Initialize the agent."""
        self.name = name
        
        # Configure Gemini API
        genai.configure(api_key=settings.gemini_api_key)
        
        # Initialize LangChain Gemini integration
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.3,
            google_api_key=settings.gemini_api_key
        )
        logger.info(f"Initialized {self.name} agent with Gemini model: {model_name}")
    
    @abstractmethod
    async def analyze(self, context: Dict[str, Any]) -> AgentResult:
        """Perform analysis and return results."""
        pass
    
    def create_explanation(
        self,
        data: Dict[str, Any],
        prompt_template: str
    ) -> str:
        """Generate explanation using LLM."""
        try:
            prompt = ChatPromptTemplate.from_template(prompt_template)
            chain = prompt | self.llm
            response = chain.invoke({"data": data})
            return response.content
        except Exception as e:
            logger.error(f"Error generating explanation: {e}")
            return "Explanation generation failed."
    
    def format_result(
        self,
        data: Dict[str, Any],
        confidence: float,
        explanation: str
    ) -> AgentResult:
        """Format analysis result."""
        return AgentResult(
            agent_name=self.name,
            timestamp=datetime.now(),
            data=data,
            confidence=confidence,
            explanation=explanation
        )

