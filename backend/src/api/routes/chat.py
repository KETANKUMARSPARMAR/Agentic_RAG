import json
import logging
import time

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from ..dependencies import get_container, get_query_use_case
from ..schemas.chat_schemas import QueryRequest, QueryResponse, CitationResponse
from ...application.dto.query_dto import QueryRequestDTO
from ...application.use_cases import QueryDocumentsUseCase
from ...infrastructure.container import Container

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    request: QueryRequest,
    query_use_case: QueryDocumentsUseCase = Depends(get_query_use_case),
):
    """Submit a question and get an answer."""
    logger.info(f"Received query: {request.question[:100]}")

    dto = QueryRequestDTO(
        question=request.question,
        document_ids=request.document_ids,
        max_citations=request.max_citations,
    )

    result = await query_use_case.execute(dto)

    return QueryResponse(
        query_id=result.query_id,
        question=result.question,
        answer=result.answer,
        citations=[
            CitationResponse(
                document_id=c.document_id,
                document_name=c.document_name,
                chunk_id=c.chunk_id,
                text_excerpt=c.text_excerpt,
                relevance_score=c.relevance_score,
                page_number=c.page_number,
            )
            for c in result.citations
        ],
        confidence_score=result.confidence_score,
        processing_time_ms=result.processing_time_ms,
        created_at=result.created_at,
    )


@router.post("/query/stream")
async def query_documents_stream(
    request: QueryRequest,
    container: Container = Depends(get_container),
):
    """Stream response for a question."""
    logger.info(f"Received streaming query: {request.question[:100]}")

    async def generate():
        start_time = time.time()

        try:
            # Initialize agent
            from ...agents.graph import create_rag_agent

            rag_agent = create_rag_agent(
                llm_service=container.llm_service,
                embedding_service=container.embedding_service,
                vector_store=container.vector_store,
                settings=container.settings,
            )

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
                "regeneration_attempt": 0,
                "final_answer": None,
                "confidence_score": 0.0,
                "error_message": None,
            }

            # Stream status updates
            yield f"data: {json.dumps({'type': 'status', 'content': 'Analyzing query...'})}\n\n"

            # Run the agent (we can't truly stream LangGraph yet, but we can provide updates)
            result = await rag_agent.ainvoke(initial_state)

            yield f"data: {json.dumps({'type': 'status', 'content': 'Generating answer...'})}\n\n"

            logger.info(f"Result: {result}")

            # Stream the answer
            answer = result.get("final_answer") or result.get("generated_answer") or "No answer generated"

            # Stream answer in chunks
            words = answer.split()
            chunk_size = 5
            for i in range(0, len(words), chunk_size):
                chunk = " ".join(words[i:i + chunk_size])
                yield f"data: {json.dumps({'type': 'token', 'content': chunk + ' '})}\n\n"

            # Stream citations
            for citation in result.get("citations", [])[:request.max_citations]:
                yield f"data: {json.dumps({'type': 'citation', 'content': '', 'metadata': citation})}\n\n"

            # Done
            processing_time = int((time.time() - start_time) * 1000)
            yield f"data: {json.dumps({'type': 'done', 'content': '', 'metadata': {'processing_time_ms': processing_time, 'confidence_score': result.get('confidence_score', 0.0)}})}\n\n"

        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
