import logging

from ...domain.interfaces.llm_service import ILLMService
from ..state import AgentState

logger = logging.getLogger(__name__)

QUERY_ANALYSIS_PROMPT = """Analyze the user's question and determine its type and key search terms.

Question: {question}

Respond in JSON format:
{{
    "query_type": "factual|analytical|conversational|unclear",
    "search_keywords": ["keyword1", "keyword2", "keyword3"],
    "reformulated_query": "optimized search query for vector similarity"
}}

Query types:
- factual: Questions seeking specific facts or data
- analytical: Questions requiring reasoning or synthesis
- conversational: General chat or greetings
- unclear: Ambiguous or unclear questions

Make the reformulated_query focused and specific for semantic search."""


def create_query_analyzer_node(llm_service: ILLMService):
    """Create a query analyzer node."""

    async def query_analyzer_node(state: AgentState) -> dict:
        """Analyze and classify the incoming query."""
        logger.info(f"Analyzing query: {state['original_query'][:100]}")

        prompt = QUERY_ANALYSIS_PROMPT.format(question=state["original_query"])
        result = await llm_service.generate_json(prompt)

        query_type = result.get("query_type", "factual")
        reformulated = result.get("reformulated_query", state["original_query"])

        logger.info(f"Query type: {query_type}, reformulated: {reformulated[:100]}")

        return {
            "query_type": query_type,
            "current_query": reformulated,
        }

    return query_analyzer_node
