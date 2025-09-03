import json
from typing import Dict, Any, AsyncGenerator
from core.services.llm_service import LLMService
from core.services.browser_service import BrowserService


class DeepResearchService:
    def __init__(self):
        self.llm_service = LLMService()
        self.browser_service = BrowserService()

    async def classify_query(self, query: str) -> Dict[str, Any]:
        """Classify query intent: comparative_analysis, informational_research, investigative_research, transactional_research, problem_solving_research"""

        classification_prompt = f"""
        Analyze this research query and classify it into one of these categories:
        - comparative_analysis: Comparing products, services, options, solutions
        - informational_research: Finding facts, explanations, how-to guides, academic information
        - investigative_research: Deep-dive analysis, market research, trends, comprehensive reports
        - transactional_research: Price checking, deals, availability, booking, purchasing research
        - problem_solving_research: Troubleshooting, solutions, fixes, step-by-step guidance

        Query: "{query}"

        IMPORTANT: Respond with ONLY valid JSON, nothing else:
        {{
            "category": "comparative_analysis",
            "confidence": 0.9,
            "reasoning": "brief explanation",
            "expected_complexity": "medium",
            "likely_form_interactions": false
        }}
        """

        messages = [{"role": "user", "content": classification_prompt}]

        try:
            response = await self.llm_service.generate("query_classification", messages)
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            return {
                "category": "informational_research",
                "confidence": 0.5,
                "reasoning": f"Classification failed: {str(e)}",
                "expected_complexity": "medium",
                "likely_form_interactions": False,
            }

    async def plan_research_strategy(
        self, query: str, classification: Dict[str, Any]
    ) -> str:
        """Generate simple browser automation instructions based on query type"""

        category = classification.get("category", "informational_research")

        if category == "comparative_analysis":
            return f"Go to Google search results for '{query}' and visit the top 3 comparison websites to analyze both products in detail."

        elif category == "transactional_research":
            return f"Go to Google search results for '{query} deals discounts' and visit the top 3 shopping websites to compare prices."

        elif category == "investigative_research":
            return f"Go to Google search results for '{query} analysis trends report' and visit the top 3 authoritative sources for detailed information."

        elif category == "problem_solving_research":
            return f"Go to Google search results for '{query} solution fix troubleshoot' and visit the top 3 support or tutorial websites."

        else:  # informational_research
            return f"Go to Google search results for '{query}' and visit the top 3 most relevant websites to gather comprehensive information."

    async def deep_research_stream(
        self, query: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Main orchestration method - coordinates LLM planning + browser execution"""

        try:
            # Step 1: Classify query
            yield {
                "stage": "classification",
                "status": "started",
                "message": "Analyzing query and planning research approach...",
            }

            classification = await self.classify_query(query)

            yield {
                "stage": "classification",
                "status": "completed",
                "data": classification,
            }

            # Step 2: Plan research strategy
            yield {
                "stage": "planning",
                "status": "started",
                "message": "Creating research strategy based on query type...",
            }

            strategy = await self.plan_research_strategy(query, classification)

            yield {
                "stage": "planning",
                "status": "completed",
                "data": {"strategy": strategy},
            }

            # Step 3: Execute browser automation with streaming
            yield {
                "stage": "execution",
                "status": "started",
                "message": "Starting browser automation...",
            }

            # Stream browser actions in real-time
            async for browser_update in self.browser_service.execute_with_stream(
                strategy
            ):
                yield {
                    "stage": "execution",
                    "status": "in_progress",
                    "browser_action": browser_update,
                }

            # Final summary
            yield {
                "stage": "completion",
                "status": "completed",
                "message": "Research completed successfully",
                "summary": self.browser_service.get_session_summary(),
            }

        except Exception as e:
            yield {"stage": "error", "status": "failed", "error": str(e)}
