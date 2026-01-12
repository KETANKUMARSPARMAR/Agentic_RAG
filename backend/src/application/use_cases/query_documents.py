import logging
import time
from typing import Optional

from ..dto.query_dto import CitationDTO, QueryRequestDTO, QueryResponseDTO

logger = logging.getLogger(__name__)


class QueryDocumentsUseCase:
    """Use case for querying documents using RAG agent."""

    def __init__(self, rag_agent) -> None:
        self._rag_agent = rag_agent

    async def execute(self, request: QueryRequestDTO) -> QueryResponseDTO:
        """Execute document query using LangGraph agent."""
        start_time = time.time()

        # Initialize agent state
        initial_state = {
            "original_query": request.question,
            "current_query": request.question,
            "document_filter": request.document_ids,
            "query_type": "factual",
            "retrieved_documents": [],
            "graded_documents": [],
            "generated_answer": None,
            "citations": [],
            "retrieval_attempts": 0,
            "max_retrieval_attempts": 3,
            "should_rewrite_query": False,
            "hallucination_detected": False,
            "final_answer": None,
            "confidence_score": 0.0,
            "error_message": None,
        }

        # Run the agent
        result = await self._rag_agent.ainvoke(initial_state)

        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)

        # Build citations from result
        citations = []
        for citation_data in result.get("citations", []):
            citations.append(
                CitationDTO(
                    document_id=citation_data.get("document_id", ""),
                    document_name=citation_data.get("document_name", ""),
                    chunk_id=citation_data.get("chunk_id", ""),
                    text_excerpt=citation_data.get("text_excerpt", "")[:300],
                    relevance_score=citation_data.get("relevance_score", 0.0),
                    page_number=citation_data.get("page_number"),
                )
            )

        # Build response
        response = QueryResponseDTO(
            question=request.question,
            answer=result.get("final_answer") or result.get("generated_answer") or "I couldn't find relevant information to answer your question.",
            citations=citations[:request.max_citations],
            confidence_score=result.get("confidence_score", 0.0),
            processing_time_ms=processing_time_ms,
        )

        return response
