import logging
from typing import Optional

from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.exceptions import UnexpectedResponse

from ...domain.exceptions import VectorStoreException
from ...domain.interfaces.vector_store import IVectorStore, VectorSearchResult

logger = logging.getLogger(__name__)


class QdrantVectorStore(IVectorStore):
    """QDrant implementation of vector store."""

    def __init__(
        self,
        client: QdrantClient,
        collection_name: str,
        embedding_dimension: int,
    ) -> None:
        self._client = client
        self._collection_name = collection_name
        self._embedding_dimension = embedding_dimension

    async def initialize(self) -> None:
        """Initialize the vector store (create collection if needed)."""
        try:
            collections = self._client.get_collections().collections
            collection_names = [c.name for c in collections]

            if self._collection_name not in collection_names:
                self._client.create_collection(
                    collection_name=self._collection_name,
                    vectors_config=models.VectorParams(
                        size=self._embedding_dimension,
                        distance=models.Distance.COSINE,
                    ),
                )
                logger.info(f"Created collection: {self._collection_name}")
            else:
                logger.info(f"Collection already exists: {self._collection_name}")

        except Exception as e:
            raise VectorStoreException("initialize", str(e))

    async def upsert(
        self,
        ids: list[str],
        vectors: list[list[float]],
        payloads: list[dict],
    ) -> None:
        """Insert or update vectors with payloads."""
        try:
            points = [
                models.PointStruct(
                    id=idx,
                    vector=vector,
                    payload=payload,
                )
                for idx, (id_, vector, payload) in enumerate(zip(ids, vectors, payloads))
            ]

            # Store the actual IDs in payload for retrieval
            for point, id_ in zip(points, ids):
                point.payload["_id"] = id_

            self._client.upsert(
                collection_name=self._collection_name,
                points=points,
            )
            logger.debug(f"Upserted {len(points)} vectors")

        except Exception as e:
            raise VectorStoreException("upsert", str(e))

    async def search(
        self,
        query_vector: list[float],
        limit: int = 10,
        filter_document_ids: Optional[list[str]] = None,
    ) -> list[VectorSearchResult]:
        """Search for similar vectors."""
        try:
            # Build filter if document IDs specified
            query_filter = None
            if filter_document_ids:
                query_filter = models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchAny(any=filter_document_ids),
                        )
                    ]
                )

            results = self._client.query_points(
                collection_name=self._collection_name,
                query=query_vector,
                limit=limit,
                query_filter=query_filter,
            )

            return [
                VectorSearchResult(
                    id=hit.payload.get("_id", str(hit.id)),
                    score=hit.score,
                    payload=hit.payload,
                )
                for hit in results.points
            ]

        except Exception as e:
            raise VectorStoreException("search", str(e))

    async def delete_by_document_id(self, document_id: str) -> None:
        """Delete all vectors for a specific document."""
        try:
            self._client.delete(
                collection_name=self._collection_name,
                points_selector=models.FilterSelector(
                    filter=models.Filter(
                        must=[
                            models.FieldCondition(
                                key="document_id",
                                match=models.MatchValue(value=document_id),
                            )
                        ]
                    )
                ),
            )
            logger.debug(f"Deleted vectors for document: {document_id}")

        except Exception as e:
            raise VectorStoreException("delete", str(e))

    async def get_collection_info(self) -> dict:
        """Get information about the collection."""
        try:
            info = self._client.get_collection(self._collection_name)
            return {
                "name": self._collection_name,
                "vectors_count": info.vectors_count,
                "points_count": info.points_count,
                "status": info.status.value,
            }
        except UnexpectedResponse:
            return {
                "name": self._collection_name,
                "vectors_count": 0,
                "points_count": 0,
                "status": "not_found",
            }
        except Exception as e:
            raise VectorStoreException("get_info", str(e))
