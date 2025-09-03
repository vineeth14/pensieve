import json
from typing import Literal, Optional
from pydantic import BaseModel
from core.services.llm_service import LLMService


class QueryResult(BaseModel):
    query_type: Literal["greeting", "search"]
    enhanced_query: str
    confidence: float
    ready_for_search: bool


class QueryProcessingService:
    def __init__(self, llm_service: LLMService) -> None:
        self.llm_service = llm_service

    async def process(self, query: str, history: Optional[list] = None) -> QueryResult:
        system_prompt = """Classify and enhance queries. Return JSON
        only:

        For greetings/casual chat:
        {"query_type": "greeting", "enhanced_query": "friendly response",
        "confidence": 0.95, "ready_for_search": false}

        For search queries:
        {"query_type": "search", "enhanced_query": "optimized search terms",
        "confidence": 0.90, "ready_for_search": true}

        Examples:
        - "Hi" → {"query_type": "greeting", "enhanced_query": "Hello! How can I
        help you?", "confidence": 0.98, "ready_for_search": false}
        - "What is Docker?" → {"query_type": "search", "enhanced_query": "Docker
        containerization platform overview", "confidence": 0.95,
        "ready_for_search": true}
        - "How does it work?" → {"query_type": "search", "enhanced_query":
        "[context from history] working mechanism", "confidence": 0.85,
        "ready_for_search": true}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Query: {query}"},
        ]

        if history:
            context = "\n".join(
                [f"{msg['role']}: {msg['content']}" for msg in history[-3:]]
            )
            messages.append({"role": "user", "content": f"Recent context: {context}"})
        
        response = await self.llm_service.generate("query_classification", messages)
        result = json.loads(response.choices[0].message.content)
        return QueryResult(**result)
