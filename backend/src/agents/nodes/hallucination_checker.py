import logging

from ...domain.interfaces.llm_service import ILLMService
from ..state import AgentState

logger = logging.getLogger(__name__)

HALLUCINATION_CHECK_PROMPT = """Check if the answer is grounded in the provided context.

Context documents:
{context}

Generated answer:
{answer}

Check if every claim in the answer can be verified from the context.
Respond in JSON:
{{
    "grounded": true/false,
    "issues": ["list of claims not supported by context"]
}}"""


def create_hallucination_checker_node(llm_service: ILLMService):
    """Create a hallucination checker node."""

    async def hallucination_checker_node(state: AgentState) -> dict:
        """Check if the generated answer is grounded in the context."""
        logger.info("Checking for hallucinations")

        if not state["graded_documents"] or not state["generated_answer"]:
            return {
                "hallucination_detected": False,
                "final_answer": state["generated_answer"],
            }

        # Build context
        context = "\n\n".join(
            f"[{idx}] {doc.content}"
            for idx, doc in enumerate(state["graded_documents"], 1)
        )

        prompt = HALLUCINATION_CHECK_PROMPT.format(
            context=context[:4000],  # Limit context length
            answer=state["generated_answer"],
        )

        try:
            result = await llm_service.generate_json(prompt)
            is_grounded = result.get("grounded", True)
            issues = result.get("issues", [])

            if not is_grounded:
                logger.warning(f"Hallucination detected: {issues}")

                # If we haven't tried regenerating, flag for regeneration
                if state.get("regeneration_attempt", 0) < 1:
                    return {
                        "hallucination_detected": True,
                        "regeneration_attempt": state.get("regeneration_attempt", 0) + 1,
                    }

            logger.info(f"Hallucination check passed: grounded={is_grounded}")
            return {
                "hallucination_detected": False,
                "final_answer": state["generated_answer"],
            }

        except Exception as e:
            logger.warning(f"Hallucination check failed: {e}")
            # If check fails, accept the answer
            return {
                "hallucination_detected": False,
                "final_answer": state["generated_answer"],
            }

    return hallucination_checker_node
