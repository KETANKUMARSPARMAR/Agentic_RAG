import logging

from ...domain.interfaces.embedding_service import IEmbeddingService
from ...domain.interfaces.vector_store import IVectorStore
from ..state import AgentState, RetrievedDocument

logger = logging.getLogger(__name__)


def create_retriever_node(
    vector_store: IVectorStore,
    embedding_service: IEmbeddingService,
):
    """Create a retriever node."""

    async def retriever_node(state: AgentState) -> dict:
        """Retrieve relevant documents from vector store."""
        logger.info(f"Retrieving documents for: {state['current_query'][:100]}")

        # Generate query embedding
        query_embedding = await embedding_service.embed_query(state["current_query"])

        # Search vector store
        results = await vector_store.search(
            query_vector=query_embedding,
            limit=10,
            filter_document_ids=state.get("document_filter"),
        )

        # Convert to RetrievedDocument objects
        retrieved_docs = [
            RetrievedDocument(
                chunk_id=r.id,
                document_id=r.payload.get("document_id", ""),
                document_name=r.payload.get("document_name", ""),
                content=r.payload.get("content", ""),
                relevance_score=r.score,
                page_number=r.payload.get("page_number"),
            )
            for r in results
        ]

        logger.info(f"Retrieved {len(retrieved_docs)} documents")

        return {
            "retrieved_documents": retrieved_docs,
            "retrieval_attempts": state["retrieval_attempts"] + 1,
        }

    return retriever_node
