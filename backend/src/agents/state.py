from dataclasses import dataclass
from typing import Literal, Optional, TypedDict


@dataclass
class RetrievedDocument:
    """A document chunk retrieved from vector store."""

    chunk_id: str
    document_id: str
    document_name: str
    content: str
    relevance_score: float
    page_number: Optional[int] = None


class AgentState(TypedDict):
    """State for the RAG agent graph."""

    # Input
    original_query: str
    document_filter: Optional[list[str]]

    # Query Processing
    current_query: str  # May be rewritten
    query_type: Literal["factual", "analytical", "conversational", "unclear"]

    # Retrieval
    retrieved_documents: list[RetrievedDocument]
    graded_documents: list[RetrievedDocument]  # After relevance grading

    # Generation
    generated_answer: Optional[str]
    citations: list[dict]

    # Control Flow
    retrieval_attempts: int
    max_retrieval_attempts: int
    should_rewrite_query: bool
    hallucination_detected: bool
    regeneration_attempt: int

    # Output
    final_answer: Optional[str]
    confidence_score: float
    error_message: Optional[str]
