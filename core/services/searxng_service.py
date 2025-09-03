import httpx
from typing import List, Optional

from httpx._transports import base
from core.models.search import SearchResponse, SearchResult, SearchRequest


class SearxNGService:
    def __init__(self):
        self.instances = [
            "https://etsi.me",
            "https://baresearch.org/",
            "https://searx.sev.monster/",
            "https://ooglester.com/",
        ]
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        self.client = httpx.AsyncClient(timeout=10.0, headers=headers)

    async def search(self, query: str, **kwargs) -> SearchResponse:
        # Quick DuckDuckGo API for testing (comment out to use SearxNG)
        try:
            params = {
                "q": query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1"
            }
            
            response = await self.client.get("https://api.duckduckgo.com/", params=params)
            response.raise_for_status()
            data = response.json()
            
            results = []
            
            # DuckDuckGo instant answer
            if data.get("Abstract"):
                results.append(SearchResult(
                    title=data.get("Heading", "DuckDuckGo Result"),
                    url=data.get("AbstractURL", ""),
                    content=data.get("Abstract", ""),
                    score=1.0
                ))
            
            # Related topics
            for topic in data.get("RelatedTopics", []):
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append(SearchResult(
                        title=topic.get("Text", "").split(" - ")[0],
                        url=topic.get("FirstURL", ""),
                        content=topic.get("Text", ""),
                        score=0.8
                    ))
            
            return SearchResponse(
                results=results, 
                query=query, 
                total_results=len(results)
            )
            
        except Exception as e:
            raise Exception(f"DuckDuckGo search failed: {e}")
        
        # Original SearxNG code (commented out for testing)
        # for instance in self.instances:
        #     try:
        #         params = {"q": query, "format": "json", **kwargs}
        #         response = await self.client.get(f"{instance}/search", params=params)
        #         response.raise_for_status()
        #         data = response.json()
        #         results = [
        #             SearchResult(
        #                 title=r.get("title", ""),
        #                 url=r.get("url", ""),
        #                 content=r.get("content", ""),
        #                 score=r.get("score"),
        #             )
        #             for r in data.get("results", [])
        #         ]
        #         return SearchResponse(
        #             results=results, query=query, total_results=len(results)
        #         )
        #     except Exception:
        #         continue
        # raise Exception("All SearxNG instances failed")
