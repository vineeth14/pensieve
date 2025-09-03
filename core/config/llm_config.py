from pydantic import BaseModel
from typing import Optional, Dict


class LLMConfig(BaseModel):
    model: str
    temperature: float = 0.1
    max_tokens: int = 1000
    fallback_model: Optional[str] = None
    base_url: Optional[str] = None


LLM_MODELS: Dict[str, LLMConfig] = {
    "query_classification": LLMConfig(
        model="ollama/qwen3:4b",
        temperature=0.1,
        max_tokens=200,
        base_url="http://23.136.216.138:11436",
        fallback_model="",
    ),
    "query_enhancement": LLMConfig(
        model="ollama/qwen3:4b",
        temperature=0.1,
        max_tokens=200,
        base_url="http://23.136.216.138:11436",
        fallback_model="",
    ),
    "result_analysis": LLMConfig(
        model="ollama/qwen3:4b", 
        temperature=0.2, 
        max_tokens=500,
        base_url="http://23.136.216.138:11436"
    ),
    "chat_response": LLMConfig(
        model="gemini-flash-lite", temperature=0.7, max_tokens=1500
    ),
    "summarization": LLMConfig(
        model="ollama/qwen3:4b", 
        temperature=0.1,
        base_url="http://23.136.216.138:11436"
    ),
    "research_planning": LLMConfig(
        model="ollama/deepseek-r1:7b",
        temperature=0.1,
        max_tokens=500,
        base_url="http://23.136.216.138:11435",
        fallback_model="gpt-4o"
    ),
    "browser_instruction": LLMConfig(
        model="ollama/qwen3:4b",
        temperature=0.1,
        max_tokens=300,
        base_url="http://23.136.216.138:11436"
    ),
}
