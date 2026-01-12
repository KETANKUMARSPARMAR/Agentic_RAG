import logging

from ...domain.interfaces.llm_service import ILLMService
from ..state import AgentState

logger = logging.getLogger(__name__)

REWRITE_PROMPT = """The search for relevant documents didn't return enough results.
Please rewrite the query to be more effective for semantic search.

Original question: {original_query}
Previous search query: {current_query}
Attempt number: {attempt}

Generate a better search query that:
1. Uses different keywords or synonyms
2. Is more specific or more general as appropriate
3. Focuses on key concepts

Respond with just the rewritten query, no explanation."""


def create_query_rewriter_node(llm_service: ILLMService):
    """Create a query rewriter node."""

    async def query_rewriter_node(state: AgentState) -> dict:
        """Rewrite query to improve retrieval."""
        logger.info(f"Rewriting query (attempt {state['retrieval_attempts']})")

        prompt = REWRITE_PROMPT.format(
            original_query=state["original_query"],
            current_query=state["current_query"],
            attempt=state["retrieval_attempts"],
        )

        rewritten_query = await llm_service.generate(prompt)
        rewritten_query = rewritten_query.strip().strip('"').strip("'")

        logger.info(f"Rewritten query: {rewritten_query[:100]}")

        return {
            "current_query": rewritten_query,
        }

    return query_rewriter_node
