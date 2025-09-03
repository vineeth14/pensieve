from litellm import acompletion
from typing import Optional, Dict, Any
from pydantic import BaseModel
from core.config.llm_config import LLM_MODELS, LLMConfig


class LLMService:
    def __init__(self, custom_configs: Optional[Dict] = None):
        self.model_configs = custom_configs or LLM_MODELS

    async def generate(
        self,
        task_type: str,
        messages: list,
        override_config: Optional[Dict[str, Any]] = None,
    ):
        config = self.model_configs[task_type]

        if override_config:
            config = LLMConfig(**{**config.dict(), **override_config})

        try:
            completion_params = {
                "model": config.model,
                "messages": messages,
                "temperature": config.temperature,
                "max_tokens": config.max_tokens,
            }
            
            # Add base_url if specified for remote Ollama servers
            if config.base_url:
                completion_params["base_url"] = config.base_url
                
            return await acompletion(**completion_params)
            
        except Exception as e:
            if config.fallback_model:
                fallback_params = {
                    "model": config.fallback_model,
                    "messages": messages,
                    "temperature": config.temperature,
                    "max_tokens": config.max_tokens,
                }
                return await acompletion(**fallback_params)
            raise e
