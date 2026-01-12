import logging
from typing import Literal

from ..state import AgentState

logger = logging.getLogger(__name__)


def route_after_grading(state: AgentState) -> Literal["generate", "rewrite", "no_results"]:
    """Determine next step after document grading."""
    num_docs = len(state["graded_documents"])
    should_rewrite = state["should_rewrite_query"]
    attempts = state["retrieval_attempts"]
    max_attempts = state["max_retrieval_attempts"]

    logger.info(
        f"Routing after grading: {num_docs} docs, "
        f"should_rewrite={should_rewrite}, attempts={attempts}/{max_attempts}"
    )

    # If we have enough relevant documents, generate answer
    if num_docs >= 2:
        return "generate"

    # If we can try again, rewrite query
    if should_rewrite and attempts < max_attempts:
        return "rewrite"

    # If we have at least some documents, try to generate
    if num_docs > 0:
        return "generate"

    # No results found after all attempts
    return "no_results"


def route_after_hallucination_check(state: AgentState) -> Literal["accept", "regenerate"]:
    """Determine if answer should be accepted or regenerated."""
    hallucination_detected = state["hallucination_detected"]
    regeneration_attempt = state.get("regeneration_attempt", 0)

    logger.info(
        f"Routing after hallucination check: "
        f"detected={hallucination_detected}, regeneration_attempt={regeneration_attempt}"
    )

    if not hallucination_detected:
        return "accept"

    # Only allow one regeneration attempt
    if regeneration_attempt < 1:
        return "regenerate"

    # Accept even with issues after retry
    return "accept"
