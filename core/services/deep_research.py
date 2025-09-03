from typing import AsyncGenerator
from core.services.llm_service import LLMService
from core.services.browser_service import BrowserService

class DeepResearchService:
    def __init__(self):
        self.llm_service = LLMService()
        self.browser_service = BrowserService()

    async def classify_query(self, query: str)-> Dict[str, Any]:
        return await self.llm_service.generate("query_classification", messages)


    async def plan_research_strategy(self, query: str, classification: Dict) -> str:
        # use llm to create todo prompts 
        pass

    async def deep_research_stream(self, query: str)-> AsyncGenerator[Dict[str, Any], None]:
        pass
