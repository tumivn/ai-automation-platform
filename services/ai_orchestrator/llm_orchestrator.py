"""
LLM-enabled AI Orchestrator that can make actual API calls
"""
import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

try:
    from langchain_openai import ChatOpenAI
    from langchain.schema import HumanMessage, SystemMessage
    from langchain.tools import Tool
    from openai import OpenAI
    LLM_AVAILABLE = True
except ImportError as e:
    logger.warning(f"LLM libraries not available: {e}")
    LLM_AVAILABLE = False
    ChatOpenAI = None
    HumanMessage = None
    SystemMessage = None
    Tool = None
    OpenAI = None


class LLMOrchestrator:
    """
    AI Orchestrator that can make actual LLM API calls
    """
    
    def __init__(self, 
                 name: str,
                 description: str,
                 model: str = "gpt-3.5-turbo",
                 temperature: float = 0.0,
                 max_tokens: int = 500,
                 fallback_mode: bool = True):
        """
        Initialize LLM Orchestrator
        
        Args:
            name: Name of the orchestrator
            description: Description of what this orchestrator does
            model: LLM model to use
            temperature: Temperature for LLM responses
            max_tokens: Maximum tokens for responses
            fallback_mode: Whether to use fallback logic when LLM is unavailable
        """
        self.name = name
        self.description = description
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.fallback_mode = fallback_mode
        
        # Initialize LLM client
        self.llm_client = None
        self.openai_client = None
        self.is_llm_available = False
        
        self._initialize_llm()
        
        # Tools registry
        self.tools = {}
        
        # Execution history
        self.execution_history = []
        
    def _initialize_llm(self):
        """Initialize LLM clients"""
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key or api_key == 'your_openai_api_key_here':
            logger.warning("OpenAI API key not configured. Using fallback mode.")
            self.is_llm_available = False
            return
            
        if not LLM_AVAILABLE:
            logger.warning("LLM libraries not available. Using fallback mode.")
            self.is_llm_available = False
            return
            
        try:
            # Initialize LangChain ChatOpenAI
            self.llm_client = ChatOpenAI(
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                openai_api_key=api_key
            )
            
            # Initialize direct OpenAI client for simpler calls
            self.openai_client = OpenAI(api_key=api_key)
            
            # Test connection
            test_response = self.llm_client.invoke([
                SystemMessage(content="You are a test assistant."),
                HumanMessage(content="Respond with 'OK' if you can understand this.")
            ])
            
            if test_response.content.strip().upper() == 'OK':
                self.is_llm_available = True
                logger.info(f"LLM client initialized successfully with model {self.model}")
            else:
                logger.warning("LLM test failed. Using fallback mode.")
                self.is_llm_available = False
                
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {e}")
            self.is_llm_available = False
    
    def register_tool(self, name: str, func: callable, description: str):
        """Register a tool that can be used by the orchestrator"""
        self.tools[name] = {
            'function': func,
            'description': description
        }
        logger.info(f"Registered tool: {name}")
    
    def call_llm(self, system_prompt: str, user_prompt: str, structured_output: bool = False) -> str:
        """
        Make an LLM API call
        
        Args:
            system_prompt: System message to set context
            user_prompt: User prompt/question
            structured_output: Whether to request structured JSON output
            
        Returns:
            LLM response as string
        """
        if not self.is_llm_available:
            return self._fallback_response(system_prompt, user_prompt, structured_output)
        
        try:
            if structured_output:
                user_prompt += "\n\nPlease respond with a valid JSON object."
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm_client.invoke(messages)
            
            logger.info(f"LLM call successful for {self.name}")
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
            if self.fallback_mode:
                return self._fallback_response(system_prompt, user_prompt, structured_output)
            else:
                raise
    
    def _fallback_response(self, system_prompt: str, user_prompt: str, structured_output: bool) -> str:
        """Generate fallback response when LLM is not available"""
        logger.info("Using fallback logic instead of LLM")
        
        # Simple rule-based responses based on context
        if "bug" in user_prompt.lower() or "test" in user_prompt.lower():
            if structured_output:
                return json.dumps({
                    "strategy": "comprehensive_testing",
                    "test_types": ["unit", "integration"],
                    "coverage_threshold": 85,
                    "reason": "Detected code changes require thorough testing"
                })
            else:
                return "Based on the code changes, I recommend running comprehensive unit and integration tests with 85% coverage threshold."
        
        elif "user" in user_prompt.lower() or "email" in user_prompt.lower():
            if structured_output:
                return json.dumps({
                    "personalization": "medium",
                    "template": "standard_welcome",
                    "tone": "friendly",
                    "segments": ["new_user", "individual"],
                    "reason": "Standard personalization for individual user"
                })
            else:
                return "For this user, I recommend using a friendly, welcoming tone with standard personalization."
        
        else:
            if structured_output:
                return json.dumps({
                    "action": "proceed",
                    "confidence": "medium",
                    "reason": "Using fallback decision logic"
                })
            else:
                return "Proceeding with standard workflow logic."
    
    def analyze_and_decide(self, context: Dict[str, Any], decision_prompt: str) -> Dict[str, Any]:
        """
        Analyze context and make a decision using LLM
        
        Args:
            context: Context data for analysis
            decision_prompt: Specific prompt for the decision
            
        Returns:
            Decision result as dictionary
        """
        system_prompt = f"""You are {self.name}, an AI orchestrator for workflow automation.
        Your role: {self.description}
        
        Available tools: {list(self.tools.keys())}
        
        Analyze the provided context and make intelligent decisions about workflow execution.
        Always respond with valid JSON containing your analysis and recommendations."""
        
        user_prompt = f"""Context: {json.dumps(context, indent=2)}
        
        Decision needed: {decision_prompt}
        
        Please analyze this context and provide:
        1. Your assessment of the situation
        2. Recommended actions
        3. Reasoning for your decision
        4. Any tools that should be used
        
        Respond in JSON format."""
        
        response = self.call_llm(system_prompt, user_prompt, structured_output=True)
        
        try:
            decision = json.loads(response)
        except json.JSONDecodeError:
            # Fallback to simple decision
            logger.warning("Failed to parse LLM JSON response, using fallback")
            decision = {
                "assessment": "Context analyzed using fallback logic",
                "recommended_actions": ["proceed_with_default"],
                "reasoning": "JSON parsing failed, using safe defaults",
                "tools_to_use": []
            }
        
        # Record decision
        self.execution_history.append({
            'timestamp': datetime.now().isoformat(),
            'context': context,
            'decision': decision,
            'llm_used': self.is_llm_available
        })
        
        return decision
    
    def execute_tool(self, tool_name: str, context: Dict[str, Any]) -> Any:
        """Execute a registered tool"""
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not registered")
        
        tool_func = self.tools[tool_name]['function']
        try:
            result = tool_func(context)
            logger.info(f"Tool '{tool_name}' executed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool '{tool_name}' failed: {e}")
            raise
    
    def orchestrate_workflow(self, context: Dict[str, Any], workflow_goal: str) -> Dict[str, Any]:
        """
        Main orchestration method - uses LLM to determine workflow execution
        
        Args:
            context: Workflow context
            workflow_goal: Description of what the workflow should achieve
            
        Returns:
            Orchestration result
        """
        logger.info(f"Starting LLM orchestration for: {self.name}")
        
        # Use LLM to analyze and decide
        decision = self.analyze_and_decide(context, workflow_goal)
        
        # Execute recommended tools
        tool_results = {}
        for tool_name in decision.get('tools_to_use', []):
            if tool_name in self.tools:
                try:
                    result = self.execute_tool(tool_name, context)
                    tool_results[tool_name] = result
                except Exception as e:
                    tool_results[tool_name] = f"Error: {e}"
        
        # Compile final result
        orchestration_result = {
            'orchestrator': self.name,
            'llm_available': self.is_llm_available,
            'model_used': self.model if self.is_llm_available else 'fallback',
            'decision': decision,
            'tool_results': tool_results,
            'execution_time': datetime.now().isoformat()
        }
        
        logger.info(f"Orchestration completed for {self.name}")
        return orchestration_result
    
    def get_status(self) -> Dict[str, Any]:
        """Get orchestrator status"""
        return {
            'name': self.name,
            'description': self.description,
            'llm_available': self.is_llm_available,
            'model': self.model,
            'tools_registered': len(self.tools),
            'execution_count': len(self.execution_history)
        }


def create_bug_fix_orchestrator() -> LLMOrchestrator:
    """Create orchestrator for bug fix testing workflow"""
    orchestrator = LLMOrchestrator(
        name="BugFixTestOrchestrator",
        description="Analyzes bug fixes and determines optimal testing strategy",
        temperature=0.1  # Lower temperature for more consistent decisions
    )
    
    def analyze_code_impact(context):
        files = context.get('files_changed', [])
        return {
            'impact_score': len(files) * 10,
            'affected_modules': list(set([f.split('/')[0] for f in files if '/' in f])),
            'file_types': [f.split('.')[-1] for f in files if '.' in f]
        }
    
    def select_test_strategy(context):
        impact = context.get('impact_analysis', {})
        return {
            'test_types': ['unit', 'integration'] if impact.get('impact_score', 0) > 20 else ['unit'],
            'coverage_required': 90 if impact.get('impact_score', 0) > 30 else 80,
            'parallel_execution': len(context.get('files_changed', [])) > 3
        }
    
    orchestrator.register_tool("analyze_impact", analyze_code_impact, "Analyze impact of code changes")
    orchestrator.register_tool("select_strategy", select_test_strategy, "Select appropriate testing strategy")
    
    return orchestrator


def create_user_activation_orchestrator() -> LLMOrchestrator:
    """Create orchestrator for user activation workflow"""
    orchestrator = LLMOrchestrator(
        name="UserActivationOrchestrator", 
        description="Personalizes user activation experience based on user profile",
        temperature=0.7  # Higher temperature for more creative content
    )
    
    def analyze_user_segment(context):
        user_type = context.get('user_type', 'individual')
        location = context.get('location', 'unknown')
        return {
            'segment': 'enterprise' if user_type == 'business' else 'consumer',
            'region': location.split('/')[0] if '/' in location else 'unknown',
            'personalization_level': 'high' if user_type == 'business' else 'medium'
        }
    
    def generate_content_strategy(context):
        segment = context.get('segment', 'consumer')
        return {
            'template': 'enterprise_welcome' if segment == 'enterprise' else 'standard_welcome',
            'tone': 'professional' if segment == 'enterprise' else 'friendly',
            'features_to_highlight': ['api', 'integrations'] if segment == 'enterprise' else ['features', 'community']
        }
    
    orchestrator.register_tool("segment_user", analyze_user_segment, "Analyze user for segmentation")
    orchestrator.register_tool("content_strategy", generate_content_strategy, "Generate content strategy")
    
    return orchestrator