import logging

from langgraph.graph import END, StateGraph

from ..config.settings import Settings
from ..domain.interfaces.embedding_service import IEmbeddingService
from ..domain.interfaces.llm_service import ILLMService
from ..domain.interfaces.vector_store import IVectorStore
from .edges.routing import route_after_grading, route_after_hallucination_check
from .nodes import (
    create_answer_generator_node,
    create_document_grader_node,
    create_hallucination_checker_node,
    create_query_analyzer_node,
    create_query_rewriter_node,
    create_retriever_node,
)
from .state import AgentState

logger = logging.getLogger(__name__)


def create_rag_agent(
    llm_service: ILLMService,
    embedding_service: IEmbeddingService,
    vector_store: IVectorStore,
    settings: Settings,
):
    """Create the agentic RAG graph."""
    logger.info("Creating RAG agent graph")

    # Create node functions with injected dependencies
    query_analyzer = create_query_analyzer_node(llm_service)
    retriever = create_retriever_node(vector_store, embedding_service)
    document_grader = create_document_grader_node(
        llm_service, settings.relevance_threshold
    )
    query_rewriter = create_query_rewriter_node(llm_service)
    answer_generator = create_answer_generator_node(llm_service)
    hallucination_checker = create_hallucination_checker_node(llm_service)

    # Create graph with state schema
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("query_analyzer", query_analyzer)
    workflow.add_node("retriever", retriever)
    workflow.add_node("document_grader", document_grader)
    workflow.add_node("query_rewriter", query_rewriter)
    workflow.add_node("answer_generator", answer_generator)
    workflow.add_node("hallucination_checker", hallucination_checker)

    # Define edges
    workflow.set_entry_point("query_analyzer")

    # Linear flow to retrieval
    workflow.add_edge("query_analyzer", "retriever")
    workflow.add_edge("retriever", "document_grader")

    # Conditional edge after grading
    workflow.add_conditional_edges(
        "document_grader",
        route_after_grading,
        {
            "generate": "answer_generator",
            "rewrite": "query_rewriter",
            "no_results": "answer_generator",  # Let answer_generator handle empty results gracefully
        },
    )

    # Rewriter loops back to retriever
    workflow.add_edge("query_rewriter", "retriever")

    # Answer generator to hallucination checker
    workflow.add_edge("answer_generator", "hallucination_checker")

    # Conditional edge after hallucination check
    workflow.add_conditional_edges(
        "hallucination_checker",
        route_after_hallucination_check,
        {
            "accept": END,
            "regenerate": "answer_generator",
        },
    )

    # Compile the graph
    app = workflow.compile()
    logger.info("RAG agent graph compiled successfully")

    return app
