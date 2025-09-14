"""
Dify Knowledge API Client

A comprehensive async client for interacting with Dify's Knowledge API,
providing RAG (Retrieval-Augmented Generation) capabilities for external services.

This client is designed to be similar to the OpenAI client in terms of ease of use
and follows async/await patterns for optimal performance.
"""

import asyncio
import json
import os
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional, Union

import httpx
from httpx import AsyncClient, HTTPStatusError, RequestError, Response
from pydantic import BaseModel, Field

QWEN_PROVIDER = "langgenius/tongyi/tongyi"
QWEN_RERANKING_MODEL = "gte-rerank-v2"
QWEN_EMBEDDING_MODEL = "text-embedding-v4"


class DifyAPIError(Exception):
    """Base exception for Dify API errors."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        response: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


# Pydantic Models for Retrieval
class RerankingModel(BaseModel):
    """Reranking model configuration."""

    reranking_provider_name: str = Field(
        default="", description="Provider name for reranking model"
    )
    reranking_model_name: str = Field(
        default="", description="Model name for reranking"
    )


class MetadataCondition(BaseModel):
    """Metadata filtering condition."""

    name: str = Field(description="Field name to filter on")
    comparison_operator: str = Field(
        description="Comparison operator (contains, equals, etc.)"
    )
    value: str = Field(description="Value to compare against")


class MetadataFilteringConditions(BaseModel):
    """Metadata filtering conditions."""

    logical_operator: str = Field(
        default="and", description="Logical operator (and, or)"
    )
    conditions: List[MetadataCondition] = Field(
        default_factory=list, description="List of filtering conditions"
    )


class RetrievalModel(BaseModel):
    """Retrieval model configuration."""

    search_method: str = Field(
        default="keyword_search", description="Search method to use"
    )
    reranking_enable: bool = Field(
        default=False, description="Whether to enable reranking"
    )
    reranking_mode: Optional[str] = Field(default=None, description="Reranking mode")
    reranking_model: Optional[RerankingModel] = Field(
        default=None, description="Reranking model configuration"
    )
    weights: Optional[float] = Field(
        default=1.0, description="Weights for different search methods"
    )
    top_k: int = Field(default=1, description="Number of top results to return")
    score_threshold_enabled: bool = Field(
        default=False, description="Whether to enable score threshold"
    )
    score_threshold: Optional[float] = Field(
        default=None, description="Minimum score threshold"
    )
    metadata_filtering_conditions: Optional[MetadataFilteringConditions] = Field(
        default=None, description="Metadata filtering conditions"
    )


class RetrieveRequest(BaseModel):
    """Request model for retrieve operation."""

    query: str = Field(description="Search query")
    retrieval_model: Optional[RetrievalModel] = Field(
        default=None, description="Retrieval model configuration"
    )


class Dataset(BaseModel):
    id: str = Field(description="Unique identifier for the dataset")
    name: str = Field(description="Name of the dataset")
    description: str = Field(default="", description="Description of the dataset")


class BaseService:
    """Base service class for Dify API services."""

    def __init__(self, client: "DifyClient"):
        self._client = client

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        stream: bool = False,
    ) -> Union[Dict[str, Any], Response]:
        """Make an HTTP request through the client."""
        return await self._client._make_request(
            method, endpoint, json_data, params, files, stream
        )


class KnowledgeService(BaseService):
    """Service for knowledge management operations - provides access to all knowledge-related functionality."""

    DefaultRetrievalModel = RetrievalModel(
        search_method="hybrid_search",
        reranking_enable=True,
        reranking_model=RerankingModel(
            reranking_provider_name="langgenius/tongyi/tongyi",
            reranking_model_name="gte-rerank-v2",
        ),
        top_k=5,
    )

    DefaultDatasetID = "bd6aba2b-933e-4ed2-9ae3-ecd638759f91"

    # Dataset Management Methods
    async def list_datasets(
        self,
        page: int = 1,
        limit: int = 20,
        keyword: Optional[str] = None,
        tag_ids: Optional[List[str]] = None,
        include_all: bool = False,
    ) -> list[Dataset]:
        """List all datasets (knowledge bases)."""
        params = {"page": page, "limit": limit, "include_all": str(include_all).lower()}

        if keyword:
            params["keyword"] = keyword
        if tag_ids:
            params["tag_ids"] = tag_ids

        resp = await self._make_request("GET", "/datasets", params=params)
        return [Dataset(**r) for r in resp["data"]]

    async def get_dataset(self, dataset_id: str) -> Dict[str, Any]:
        """Get a specific dataset by ID."""
        return await self._make_request("GET", f"/datasets/{dataset_id}")

    async def create_dataset(
        self,
        name: str,
        description: str = "",
        indexing_technique: str = "high_quality",
        permission: str = "only_me",
        provider: str = "vendor",
        embedding_model: Optional[str] = QWEN_EMBEDDING_MODEL,
        embedding_model_provider: Optional[str] = QWEN_PROVIDER,
        retrieval_model: Optional[Dict[str, Any]] = DefaultRetrievalModel,
    ) -> Dict[str, Any]:
        """Create a new dataset."""
        data = {
            "name": name,
            "description": description,
            "indexing_technique": indexing_technique,
            "permission": permission,
            "provider": provider,
        }

        if embedding_model:
            data["embedding_model"] = embedding_model
        if embedding_model_provider:
            data["embedding_model_provider"] = embedding_model_provider
        if retrieval_model:
            data["retrieval_model"] = retrieval_model

        return await self._make_request("POST", "/datasets", json_data=data)

    async def update_dataset(
        self,
        dataset_id: str,
        name: Optional[str] = None,
        description: Optional[str] = None,
        indexing_technique: Optional[str] = None,
        permission: Optional[str] = None,
        embedding_model: Optional[str] = None,
        embedding_model_provider: Optional[str] = None,
        retrieval_model: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Update an existing dataset."""
        data = {}

        if name is not None:
            data["name"] = name
        if description is not None:
            data["description"] = description
        if indexing_technique is not None:
            data["indexing_technique"] = indexing_technique
        if permission is not None:
            data["permission"] = permission
        if embedding_model is not None:
            data["embedding_model"] = embedding_model
        if embedding_model_provider is not None:
            data["embedding_model_provider"] = embedding_model_provider
        if retrieval_model is not None:
            data["retrieval_model"] = retrieval_model

        return await self._make_request(
            "PATCH", f"/datasets/{dataset_id}", json_data=data
        )

    async def delete_dataset(self, dataset_id: str) -> None:
        """Delete a dataset."""
        await self._make_request("DELETE", f"/datasets/{dataset_id}")

    # Document Management Methods
    async def list_documents(
        self,
        dataset_id: str,
        page: int = 1,
        limit: int = 20,
        keyword: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List documents in a dataset."""
        params = {"page": page, "limit": limit}
        if keyword:
            params["keyword"] = keyword

        return await self._make_request(
            "GET", f"/datasets/{dataset_id}/documents", params=params
        )

    async def get_document(
        self, dataset_id: str, document_id: str, metadata: str = "all"
    ) -> Dict[str, Any]:
        """Get a specific document."""
        params = {"metadata": metadata}
        return await self._make_request(
            "GET", f"/datasets/{dataset_id}/documents/{document_id}", params=params
        )

    async def create_document_by_text(
        self,
        dataset_id: str,
        name: str,
        text: str,
        indexing_technique: str = "high_quality",
        process_rule: Optional[Dict[str, Any]] = None,
        doc_form: str = "text_model",
        doc_language: str = "English",
        embedding_model: Optional[str] = None,
        embedding_model_provider: Optional[str] = None,
        retrieval_model: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a document from text content."""
        data = {
            "name": name,
            "text": text,
            "indexing_technique": indexing_technique,
            "doc_form": doc_form,
            "doc_language": doc_language,
        }

        if process_rule:
            data["process_rule"] = process_rule
        if embedding_model:
            data["embedding_model"] = embedding_model
        if embedding_model_provider:
            data["embedding_model_provider"] = embedding_model_provider
        if retrieval_model:
            data["retrieval_model"] = retrieval_model

        return await self._make_request(
            "POST", f"/datasets/{dataset_id}/document/create_by_text", json_data=data
        )

    async def create_document_by_file(
        self,
        file_path: Union[str, Path, BinaryIO],
        filename: Optional[str] = None,
        dataset_id: str = DefaultDatasetID,
        indexing_technique: str = "high_quality",
        process_rule: Optional[Dict[str, Any]] = None,
        doc_form: str = "text_model",
        doc_language: str = "English",
        embedding_model: Optional[str] = None,
        embedding_model_provider: Optional[str] = None,
        retrieval_model: Optional[Dict[str, Any]] = None,
        original_document_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a document by uploading a file."""
        # Prepare form data
        form_data = {
            "indexing_technique": indexing_technique,
            "doc_form": doc_form,
            "doc_language": doc_language,
        }

        if process_rule:
            form_data["process_rule"] = json.dumps(process_rule)
        if embedding_model:
            form_data["embedding_model"] = embedding_model
        if embedding_model_provider:
            form_data["embedding_model_provider"] = embedding_model_provider
        if retrieval_model:
            form_data["retrieval_model"] = json.dumps(retrieval_model)
        if original_document_id:
            form_data["original_document_id"] = original_document_id

        # Handle file input
        if isinstance(file_path, (str, Path)):
            file_path = Path(file_path)
            if not filename:
                filename = file_path.name
            file_obj = open(file_path, "rb")
        else:
            file_obj = file_path
            if not filename:
                filename = "document"

        files = {"file": (filename, file_obj, "application/octet-stream")}

        try:
            return await self._make_request(
                "POST",
                f"/datasets/{dataset_id}/document/create_by_file",
                json_data=form_data,
                files=files,
            )
        finally:
            if isinstance(file_path, (str, Path)) and hasattr(file_obj, "close"):
                file_obj.close()

    async def update_document_by_text(
        self,
        dataset_id: str,
        document_id: str,
        name: Optional[str] = None,
        text: Optional[str] = None,
        process_rule: Optional[Dict[str, Any]] = None,
        doc_form: str = "text_model",
        doc_language: str = "English",
        retrieval_model: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Update a document with new text content."""
        data = {"doc_form": doc_form, "doc_language": doc_language}

        if name is not None:
            data["name"] = name
        if text is not None:
            data["text"] = text
        if process_rule:
            data["process_rule"] = process_rule
        if retrieval_model:
            data["retrieval_model"] = retrieval_model

        return await self._make_request(
            "POST",
            f"/datasets/{dataset_id}/documents/{document_id}/update_by_text",
            json_data=data,
        )

    async def update_document_by_file(
        self,
        dataset_id: str,
        document_id: str,
        file_path: Union[str, Path, BinaryIO],
        filename: Optional[str] = None,
        process_rule: Optional[Dict[str, Any]] = None,
        doc_form: str = "text_model",
        doc_language: str = "English",
        retrieval_model: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Update a document by uploading a new file."""
        # Prepare form data
        form_data = {"doc_form": doc_form, "doc_language": doc_language}

        if process_rule:
            form_data["process_rule"] = json.dumps(process_rule)
        if retrieval_model:
            form_data["retrieval_model"] = json.dumps(retrieval_model)

        # Handle file input
        if isinstance(file_path, (str, Path)):
            file_path = Path(file_path)
            if not filename:
                filename = file_path.name
            file_obj = open(file_path, "rb")
        else:
            file_obj = file_path
            if not filename:
                filename = "document"

        files = {"file": (filename, file_obj, "application/octet-stream")}

        try:
            return await self._make_request(
                "POST",
                f"/datasets/{dataset_id}/documents/{document_id}/update_by_file",
                json_data=form_data,
                files=files,
            )
        finally:
            if isinstance(file_path, (str, Path)) and hasattr(file_obj, "close"):
                file_obj.close()

    async def delete_document(self, dataset_id: str, document_id: str) -> None:
        """Delete a document."""
        await self._make_request(
            "DELETE", f"/datasets/{dataset_id}/documents/{document_id}"
        )

    async def get_document_indexing_status(
        self, dataset_id: str, batch_id: str
    ) -> Dict[str, Any]:
        """Get indexing status for documents in a batch."""
        return await self._make_request(
            "GET", f"/datasets/{dataset_id}/documents/{batch_id}/indexing-status"
        )

    # Document Segment Management Methods
    async def add_document_segments(
        self, dataset_id: str, document_id: str, segments: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Add segments to a document."""
        data = {"segments": segments}
        return await self._make_request(
            "POST",
            f"/datasets/{dataset_id}/documents/{document_id}/segments",
            json_data=data,
        )

    async def query_document_segments(
        self,
        dataset_id: str,
        document_id: str,
        keyword: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 20,
    ) -> Dict[str, Any]:
        """Query segments in a document."""
        params = {"page": page, "limit": limit}
        if keyword:
            params["keyword"] = keyword
        if status:
            params["status"] = status

        return await self._make_request(
            "GET",
            f"/datasets/{dataset_id}/documents/{document_id}/segments",
            params=params,
        )

    async def update_document_segment(
        self,
        dataset_id: str,
        document_id: str,
        segment_id: str,
        segment_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Update a document segment."""
        data = {"segment": segment_data}
        return await self._make_request(
            "POST",
            f"/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}",
            json_data=data,
        )

    async def delete_document_segment(
        self, dataset_id: str, document_id: str, segment_id: str
    ) -> None:
        """Delete a document segment."""
        await self._make_request(
            "DELETE",
            f"/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}",
        )

    # Batch Operations
    async def batch_update_document_status(
        self, dataset_id: str, document_ids: List[str], action: str
    ) -> Dict[str, Any]:
        """Batch update document status."""
        data = {"document_ids": document_ids}
        return await self._make_request(
            "PATCH", f"/datasets/{dataset_id}/documents/status/{action}", json_data=data
        )

    # Tag Management Methods
    async def list_dataset_tags(self, dataset_id: str) -> Dict[str, Any]:
        """List all dataset tags."""
        return await self._make_request("GET", f"/datasets/{dataset_id}/tags")

    async def create_dataset_tag(self, dataset_id: str, name: str) -> Dict[str, Any]:
        """Create a new dataset tag."""
        data = {"name": name}
        return await self._make_request(
            "POST", f"/datasets/{dataset_id}/tags", json_data=data
        )

    async def update_dataset_tag(
        self, dataset_id: str, tag_id: str, name: str
    ) -> Dict[str, Any]:
        """Update a dataset tag."""
        data = {"tag_id": tag_id, "name": name}
        return await self._make_request(
            "PATCH", f"/datasets/{dataset_id}/tags", json_data=data
        )

    async def delete_dataset_tag(self, dataset_id: str, tag_id: str) -> None:
        """Delete a dataset tag."""
        data = {"tag_id": tag_id}
        await self._make_request(
            "DELETE", f"/datasets/{dataset_id}/tags", json_data=data
        )

    async def bind_dataset_tags(
        self, dataset_id: str, tag_ids: List[str], target_id: str
    ) -> None:
        """Bind tags to a dataset."""
        data = {"tag_ids": tag_ids, "target_id": target_id}
        await self._make_request(
            "POST", f"/datasets/{dataset_id}/tags/binding", json_data=data
        )

    async def unbind_dataset_tag(
        self, dataset_id: str, tag_id: str, target_id: str
    ) -> None:
        """Unbind a tag from a dataset."""
        data = {"tag_id": tag_id, "target_id": target_id}
        await self._make_request(
            "POST", f"/datasets/{dataset_id}/tags/unbinding", json_data=data
        )

    async def get_dataset_tag_bindings(self, dataset_id: str) -> Dict[str, Any]:
        """Get tags bound to a specific dataset."""
        return await self._make_request("GET", f"/datasets/{dataset_id}/tags")

    # Retrieval Methods
    async def retrieve(
        self,
        dataset_id: str = DefaultDatasetID,
        query: str = "",
        retrieval_model: Optional[RetrievalModel] = DefaultRetrievalModel,
    ) -> Dict[str, Any]:
        """
        Retrieve relevant information from a dataset.

        Args:
            dataset_id: The dataset ID to search in
            query: The search query
            retrieval_model: Retrieval model configuration (optional)

        Returns:
            Retrieved information with relevant documents and segments

        Example:
            # Simple retrieval
            results = await client.knowledge.retrieve("dataset_id", "test query")

            # Advanced retrieval with Pydantic models
            retrieval_config = RetrievalModel(
                search_method="keyword_search",
                top_k=5,
                score_threshold_enabled=True,
                score_threshold=0.7,
                metadata_filtering_conditions=MetadataFilteringConditions(
                    logical_operator="and",
                    conditions=[
                        MetadataCondition(
                            name="document_name",
                            comparison_operator="contains",
                            value="test"
                        )
                    ]
                )
            )
            results = await client.knowledge.retrieve("dataset_id", "test query", retrieval_config)
        """
        request_data = RetrieveRequest(query=query, retrieval_model=retrieval_model)
        data = request_data.model_dump(exclude_none=True)

        return await self._make_request(
            "POST", f"/datasets/{dataset_id}/retrieve", json_data=data
        )


class DifyClient:
    """
    Async client for Dify Knowledge API.

    This client provides comprehensive access to Dify's Knowledge API endpoints,
    including dataset management, document operations, and retrieval functionality.

    Usage:
        async with DifyClient(api_key="your-key") as client:
            # Access knowledge operations through the knowledge service
            datasets = await client.knowledge.list_datasets()
            documents = await client.knowledge.list_documents(dataset_id="123")
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.dify.ai/v1",
        timeout: float = 30.0,
        max_retries: int = 3,
    ):
        """
        Initialize the Dify client.

        Args:
            api_key: Your Dify API key
            base_url: Base URL for the Dify API (default: https://api.dify.ai/v1)
            timeout: Request timeout in seconds (default: 30.0)
            max_retries: Maximum number of retries for failed requests (default: 3)
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self._client: Optional[AsyncClient] = None

        # Initialize the knowledge service
        self.knowledge = KnowledgeService(self)

    async def __aenter__(self):
        """Async context manager entry."""
        await self._ensure_client()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()

    async def _ensure_client(self) -> AsyncClient:
        """Ensure the HTTP client is initialized."""
        if self._client is None:
            self._client = AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                headers=self._get_headers(),
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=100),
            )
        return self._client

    def _get_headers(self) -> Dict[str, str]:
        """Get default headers for API requests."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "DifyClient/1.0.0",
        }

    async def _make_request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        stream: bool = False,
    ) -> Union[Dict[str, Any], Response]:
        """
        Make an HTTP request to the Dify API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            json_data: JSON data to send
            params: Query parameters
            files: Files to upload
            stream: Whether to stream the response

        Returns:
            Response data as dict or Response object for streaming

        Raises:
            DifyAPIError: If the request fails
        """
        client = await self._ensure_client()

        # Prepare headers
        headers = self._get_headers()
        if files:
            # Remove Content-Type for multipart uploads
            headers.pop("Content-Type", None)
        for attempt in range(self.max_retries + 1):
            try:
                if files:
                    response = await client.request(
                        method=method,
                        url=endpoint,
                        data=json_data,
                        files=files,
                        params=params,
                        headers=headers,
                        timeout=self.timeout,
                    )
                else:
                    response = await client.request(
                        method=method,
                        url=endpoint,
                        json=json_data,
                        params=params,
                        headers=headers,
                        timeout=self.timeout,
                    )

                response.raise_for_status()

                if stream:
                    return response

                return response.json()

            except HTTPStatusError as e:
                if e.response.status_code >= 500 and attempt < self.max_retries:
                    # Retry on server errors
                    await asyncio.sleep(2**attempt)  # Exponential backoff
                    continue

                try:
                    error_data = e.response.json()
                except:
                    error_data = {"error": e.response.text}

                raise DifyAPIError(
                    message=f"API request failed: {e.response.status_code} - {error_data.get('message', e.response.text)}",
                    status_code=e.response.status_code,
                    response=error_data,
                )

            except RequestError as e:
                if attempt < self.max_retries:
                    await asyncio.sleep(2**attempt)
                    continue
                raise DifyAPIError(f"Request failed: {str(e)}")

        raise DifyAPIError("Max retries exceeded")

    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None


# Convenience function for quick usage
async def create_dify_client(api_key: str = None, base_url: str = None) -> DifyClient:
    """
    Create and return a Dify client instance.

    Args:
        api_key: Your Dify API key
        base_url: Base URL for the Dify API

    Returns:
        DifyClient instance
    """
    if api_key is None:
        api_key = os.getenv("DIFY_API_KEY")
    if base_url is None:
        base_url = os.getenv("DIFY_BASE_URL")
    return DifyClient(api_key=api_key, base_url=base_url)


if __name__ == "__main__":
    api_key = "dataset-5LZ4XjECWG9STzfZGAGaJoTu"
    base_url = "http://10.119.13.136/v1"
    file_path = "/home/toolmanp/test.pdf"
    import uuid

    async def main():
        async with DifyClient(api_key=api_key, base_url=base_url) as client:
            print(await client.knowledge.list_datasets())

    asyncio.run(main())

