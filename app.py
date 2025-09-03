from typing import Union
import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse

from core.services.searxng_service import SearxNGService
from core.services.query_processing_service import QueryProcessingService
from core.services.llm_service import LLMService
from core.services.deep_research_service import DeepResearchService

# Initialize services
llm_service = LLMService()
query_processor = QueryProcessingService(llm_service)
searxng_service = SearxNGService()
deep_research_service = DeepResearchService()


app = FastAPI(title="Pensieve Search", version="0.1.0")


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/api/search")
async def search(query: str):
    # Comment out query processing for direct SearxNG testing
    # result = await query_processor.process(query)
    #
    # if result.ready_for_search:
    #     search_results = await searxng_service.search(query=result.enhanced_query)
    #     return search_results
    # else:
    #     return {"response": result.enhanced_query}

    # Direct SearxNG search without classification
    search_results = await searxng_service.search(query=query)
    return search_results


@app.post("/research/deep")
async def deep_research_endpoint(query: str):
    """Streaming deep research endpoint with real-time browser actions"""

    async def research_stream():
        try:
            async for update in deep_research_service.deep_research_stream(query):
                yield f"data: {json.dumps(update)}\n\n"
        except Exception as e:
            error_update = {"stage": "error", "status": "failed", "error": str(e)}
            yield f"data: {json.dumps(error_update)}\n\n"

    return StreamingResponse(research_stream(), media_type="text/event-stream")
