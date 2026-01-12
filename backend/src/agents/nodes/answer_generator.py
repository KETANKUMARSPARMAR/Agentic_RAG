import logging

from ...domain.interfaces.llm_service import ILLMService
from ..state import AgentState

logger = logging.getLogger(__name__)

GENERATION_PROMPT = """Answer the question based ONLY on the provided context.
Include citations using [1], [2], etc. for each fact you mention.

Question: {question}

Context:
{context}

Instructions:
1. Only use information from the provided context
2. Cite sources using [1], [2], etc.
3. If the context doesn't contain enough information, say so clearly
4. Be concise but comprehensive

Answer:"""

NO_CONTEXT_RESPONSE = """I couldn't find relevant information in the documents to answer your question.

This could mean:
- The documents don't contain information about this topic
- Try rephrasing your question with different keywords
- Upload additional documents that might contain the answer"""


def create_answer_generator_node(llm_service: ILLMService):
    """Create an answer generator node."""

    async def answer_generator_node(state: AgentState) -> dict:
        """Generate answer with citations from graded documents."""
        logger.info(f"Generating answer with {len(state['graded_documents'])} documents")

        if not state["graded_documents"]:
            return {
                "generated_answer": NO_CONTEXT_RESPONSE,
                "citations": [],
                "confidence_score": 0.0,
            }

        # Build context with numbered references
        context_parts = []
        citations = []

        for idx, doc in enumerate(state["graded_documents"], 1):
            context_parts.append(f"[{idx}] {doc.content}")
            citations.append({
                "reference_number": idx,
                "chunk_id": doc.chunk_id,
                "document_id": doc.document_id,
                "document_name": doc.document_name,
                "text_excerpt": doc.content[:300],
                "relevance_score": doc.relevance_score,
                "page_number": doc.page_number,
            })

        context = "\n\n".join(context_parts)

        prompt = GENERATION_PROMPT.format(
            question=state["original_query"],
            context=context,
        )

        answer = await llm_service.generate(prompt)

        # Calculate confidence based on number and quality of sources
        avg_score = sum(d.relevance_score for d in state["graded_documents"]) / len(state["graded_documents"])
        confidence = min(avg_score * (len(state["graded_documents"]) / 3), 1.0)

        logger.info(f"Generated answer with confidence: {confidence:.2f}")

        return {
            "generated_answer": answer.strip(),
            "citations": citations,
            "confidence_score": confidence,
        }

    return answer_generator_node
