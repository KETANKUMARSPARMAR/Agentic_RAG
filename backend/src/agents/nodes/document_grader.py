import logging

from ...domain.interfaces.llm_service import ILLMService
from ..state import AgentState, RetrievedDocument

logger = logging.getLogger(__name__)

GRADING_PROMPT = """You are a lenient relevance grader. Determine if the document might contain ANY information that could help answer the question, even partially.

Question: {question}

Document:
{document}

Could this document be useful for answering the question? Be lenient - if there's any chance it could help, mark it as relevant.
Respond in JSON:
{{"relevant": true, "reason": "brief explanation"}}
or
{{"relevant": false, "reason": "brief explanation"}}"""


def create_document_grader_node(llm_service: ILLMService, relevance_threshold: float = 0.3):
    """Create a document grader node."""

    async def document_grader_node(state: AgentState) -> dict:
        """Grade retrieved documents for relevance."""
        logger.info(f"Grading {len(state['retrieved_documents'])} documents with threshold {relevance_threshold}")

        graded_docs: list[RetrievedDocument] = []

        for doc in state["retrieved_documents"]:
            logger.info(f"Document {doc.chunk_id}: score={doc.relevance_score:.3f}")

            # If vector similarity is very high, include without LLM check
            if doc.relevance_score >= 0.7:
                graded_docs.append(doc)
                logger.info(f"Document {doc.chunk_id} included (high similarity: {doc.relevance_score:.3f})")
                continue

            # Skip only very low similarity documents
            if doc.relevance_score < relevance_threshold:
                logger.info(f"Skipping doc {doc.chunk_id} - very low score: {doc.relevance_score:.3f}")
                continue

            # Use LLM to verify relevance for medium-score documents
            prompt = GRADING_PROMPT.format(
                question=state["current_query"],
                document=doc.content[:1500],  # Limit content length
            )

            try:
                result = await llm_service.generate_json(prompt)
                if result.get("relevant", False):
                    graded_docs.append(doc)
                    logger.info(f"Document {doc.chunk_id} marked relevant by LLM")
                else:
                    # Even if LLM says not relevant, include if score is decent
                    if doc.relevance_score >= 0.5:
                        graded_docs.append(doc)
                        logger.info(f"Document {doc.chunk_id} included despite LLM (score: {doc.relevance_score:.3f})")
                    else:
                        logger.info(f"Document {doc.chunk_id} excluded: {result.get('reason', 'no reason')}")
            except Exception as e:
                logger.warning(f"Failed to grade document {doc.chunk_id}: {e}")
                # Include documents that fail grading
                graded_docs.append(doc)
                logger.info(f"Document {doc.chunk_id} included (grading failed)")

        # Determine if we should rewrite query
        should_rewrite = (
            len(graded_docs) < 2
            and state["retrieval_attempts"] < state["max_retrieval_attempts"]
        )

        logger.info(f"Graded documents: {len(graded_docs)} relevant, should_rewrite: {should_rewrite}")

        return {
            "graded_documents": graded_docs,
            "should_rewrite_query": should_rewrite,
        }

    return document_grader_node
