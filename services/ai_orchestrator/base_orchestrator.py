"""
Base AI Orchestrator for dynamic workflow execution
"""
import logging
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
try:
    from langchain_community.llms import OpenAI
    from langchain.agents import initialize_agent, AgentType
    from langchain.tools import Tool
    from langchain.memory import ConversationBufferMemory
    from langchain.callbacks import CallbackManager
    from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
except ImportError:
    # Fallback for basic functionality without AI
    OpenAI = None
    initialize_agent = None
    Tool = None

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class TaskResult:
    """Result of a task execution"""
    task_name: str
    status: TaskStatus
    output: Any
    error: Optional[str] = None
    metadata: Dict[str, Any] = None


class AIOrchestrator:
    """
    Base AI Orchestrator that dynamically determines and executes workflow tasks
    """
    
    def __init__(self, 
                 name: str,
                 description: str,
                 llm_model: str = "gpt-3.5-turbo",
                 temperature: float = 0.0,
                 verbose: bool = True):
        """
        Initialize AI Orchestrator
        
        Args:
            name: Name of the orchestrator
            description: Description of what this orchestrator does
            llm_model: LLM model to use
            temperature: Temperature for LLM responses
            verbose: Whether to show detailed output
        """
        self.name = name
        self.description = description
        self.verbose = verbose
        
        # Initialize LLM
        callback_manager = CallbackManager([StreamingStdOutCallbackHandler()]) if verbose else None
        self.llm = OpenAI(
            model_name=llm_model,
            temperature=temperature,
            callback_manager=callback_manager
        )
        
        # Initialize memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Tools registry
        self.tools = []
        self.tool_functions = {}
        
        # Execution history
        self.execution_history = []
        
    def register_tool(self, 
                     name: str, 
                     func: Callable,
                     description: str) -> None:
        """
        Register a tool that the AI can use
        
        Args:
            name: Tool name
            func: Function to execute
            description: Description of what the tool does
        """
        tool = Tool(
            name=name,
            func=func,
            description=description
        )
        self.tools.append(tool)
        self.tool_functions[name] = func
        logger.info(f"Registered tool: {name}")
        
    def analyze_context(self, context: Dict[str, Any]) -> str:
        """
        Analyze the context and determine execution strategy
        
        Args:
            context: Workflow context data
            
        Returns:
            Strategy description
        """
        # Create agent with registered tools
        agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=self.verbose
        )
        
        # Analyze context
        prompt = f"""
        Analyze the following context and determine the best execution strategy:
        
        Context: {context}
        
        Available tools: {[tool.name for tool in self.tools]}
        
        Provide a detailed strategy for handling this workflow, including:
        1. Which tools to use and in what order
        2. Any conditional logic needed
        3. Expected outcomes
        """
        
        strategy = agent.run(prompt)
        logger.info(f"Generated strategy: {strategy}")
        
        return strategy
        
    def execute_task(self, 
                    task_name: str,
                    context: Dict[str, Any]) -> TaskResult:
        """
        Execute a specific task
        
        Args:
            task_name: Name of the task to execute
            context: Execution context
            
        Returns:
            TaskResult object
        """
        try:
            logger.info(f"Executing task: {task_name}")
            
            # Get tool function
            if task_name not in self.tool_functions:
                raise ValueError(f"Unknown task: {task_name}")
                
            func = self.tool_functions[task_name]
            
            # Execute task
            output = func(context)
            
            result = TaskResult(
                task_name=task_name,
                status=TaskStatus.SUCCESS,
                output=output
            )
            
        except Exception as e:
            logger.error(f"Task {task_name} failed: {e}")
            result = TaskResult(
                task_name=task_name,
                status=TaskStatus.FAILED,
                output=None,
                error=str(e)
            )
            
        self.execution_history.append(result)
        return result
        
    def orchestrate(self, context: Dict[str, Any]) -> List[TaskResult]:
        """
        Main orchestration method - analyzes context and executes tasks dynamically
        
        Args:
            context: Workflow context
            
        Returns:
            List of task results
        """
        logger.info(f"Starting orchestration for: {self.name}")
        
        # Clear execution history
        self.execution_history = []
        
        # Create agent
        agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=self.verbose
        )
        
        # Generate and execute plan
        prompt = f"""
        You are orchestrating a workflow with the following context:
        {context}
        
        Execute the appropriate tools to complete the workflow.
        Available tools: {[tool.name for tool in self.tools]}
        
        Execute the workflow step by step.
        """
        
        try:
            result = agent.run(prompt)
            logger.info(f"Orchestration completed: {result}")
            
        except Exception as e:
            logger.error(f"Orchestration failed: {e}")
            
        return self.execution_history
        
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of execution history"""
        total_tasks = len(self.execution_history)
        successful = sum(1 for r in self.execution_history if r.status == TaskStatus.SUCCESS)
        failed = sum(1 for r in self.execution_history if r.status == TaskStatus.FAILED)
        
        return {
            'total_tasks': total_tasks,
            'successful': successful,
            'failed': failed,
            'success_rate': successful / total_tasks if total_tasks > 0 else 0,
            'tasks': [
                {
                    'name': r.task_name,
                    'status': r.status.value,
                    'error': r.error
                }
                for r in self.execution_history
            ]
        }


class WorkflowOrchestrator(AIOrchestrator):
    """Extended orchestrator with workflow-specific capabilities"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.decision_points = {}
        
    def add_decision_point(self, 
                          name: str,
                          condition_evaluator: Callable,
                          true_path: List[str],
                          false_path: List[str]):
        """
        Add a decision point to the workflow
        
        Args:
            name: Decision point name
            condition_evaluator: Function to evaluate condition
            true_path: Tasks to execute if condition is true
            false_path: Tasks to execute if condition is false
        """
        self.decision_points[name] = {
            'evaluator': condition_evaluator,
            'true_path': true_path,
            'false_path': false_path
        }
        
    def execute_conditional_path(self, 
                                decision_name: str,
                                context: Dict[str, Any]) -> List[TaskResult]:
        """Execute tasks based on conditional logic"""
        if decision_name not in self.decision_points:
            raise ValueError(f"Unknown decision point: {decision_name}")
            
        decision = self.decision_points[decision_name]
        
        # Evaluate condition
        condition_result = decision['evaluator'](context)
        
        # Choose path
        tasks_to_execute = decision['true_path'] if condition_result else decision['false_path']
        
        # Execute tasks
        results = []
        for task_name in tasks_to_execute:
            result = self.execute_task(task_name, context)
            results.append(result)
            
            # Stop if task failed
            if result.status == TaskStatus.FAILED:
                break
                
        return results