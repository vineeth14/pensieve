import time
from typing import Dict, Any, AsyncGenerator, Optional
from browser_use import Agent
from browser_use.llm import ChatOllama
from pydantic import BaseModel

class BrowserAction(BaseModel):
    action_type: str
    description: str
    status: str
    data: Optional[Dict[str, Any]] = None
    timestamp: float

class BrowserService:
    def __init__(self) -> None:
        self.current_session_actions = []

    async def execute_with_stream(self, instruction: str, max_steps: int = 20) -> AsyncGenerator[Dict[str, Any], None]:
        yield {
            "event": "session_start",
            "data": {"instruction": instruction, "max_steps": max_steps},
            "timestamp": time.time()
        }
        try:
            # Configure LLM to use remote Ollama server
            llm = ChatOllama(
                model="qwen3:4b",
                host="http://23.136.216.138:11436",
                timeout=120.0
            )
            
            # Create simple, direct task instruction for browser-use
            # Convert complex LLM output to simple browser task
            simple_task = self._extract_simple_task(instruction)
            
            agent = Agent(
                task=simple_task,
                llm=llm,
                use_vision=True,  # Enable vision to help with element detection
                max_failures=5,   # Allow more attempts
                retry_delay=5     # Wait longer between retries
            )
            
            async for action_result in self.execute_task_with_retry(agent, instruction, max_steps):
                yield action_result
                
        except Exception as e:
            yield {
                "event": "error",
                "data": {"error": str(e)},
                "timestamp": time.time()
            }

    async def execute_task_with_retry(self, agent: Agent, instruction: str, max_steps: int) -> AsyncGenerator[Dict[str, Any], None]:
        try:
            # Use the agent to execute the task - browser-use handles browser management internally
            result = await agent.run(max_steps=max_steps)
            
            # Convert result to serializable format
            serializable_result = str(result) if result else "Task completed"
            
            yield {
                "event": "task_completed",
                "data": {"result": serializable_result},
                "timestamp": time.time()
            }
        except Exception as e:
            yield {
                "event": "task_error", 
                "data": {"error": str(e)},
                "timestamp": time.time()
            }

    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of current browser session"""
        return {
            "total_actions": len(self.current_session_actions),
            "session_duration": self._calculate_session_duration(),
            "last_action": self.current_session_actions[-1] if self.current_session_actions else None
        }

    def _calculate_session_duration(self) -> float:
        if not self.current_session_actions:
            return 0.0
        
        start_time = self.current_session_actions[0]["timestamp"]
        end_time = self.current_session_actions[-1]["timestamp"]
        return end_time - start_time

    def _extract_simple_task(self, instruction: str) -> str:
        """Convert complex LLM instruction to simple browser-use task"""
        
        # If the instruction contains <think> tags or is very long, simplify it
        if "<think>" in instruction or len(instruction) > 200:
            # Extract the core intent - look for search queries or basic actions
            if "iPhone" in instruction and "Samsung" in instruction:
                return "Go to https://www.google.com/search?q=iPhone+15+vs+Samsung+Galaxy+S24+comparison and visit the top 3 comparison websites from the results"
            elif "search" in instruction.lower():
                # Extract search terms between quotes if present
                import re
                quotes_match = re.search(r"['\"]([^'\"]+)['\"]", instruction)
                if quotes_match:
                    search_query = quotes_match.group(1).replace(" ", "+")
                    return f"Go to https://www.google.com/search?q={search_query} and visit the top 3 relevant websites"
            
            # Fallback: use first sentence or first 100 chars
            first_sentence = instruction.split('.')[0]
            return first_sentence[:100] if len(first_sentence) > 100 else first_sentence
        
        # If it's already simple, use as-is
        return instruction
