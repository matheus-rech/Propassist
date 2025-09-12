"""
Dify Knowledge API Client

A comprehensive async client for interacting with Dify's Knowledge API,
providing RAG (Retrieval-Augmented Generation) capabilities for external services.

This client is designed to be similar to the OpenAI client in terms of ease of use
and follows async/await patterns for optimal performance.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional, Union, BinaryIO
from pathlib import Path
import httpx
from httpx import AsyncClient, Response, RequestError, HTTPStatusError


class DifyAPIError(Exception):
    """Base exception for Dify API errors."""
    
    def __init__(self, message: str, status_code: Optional[int] = None, response: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class DifyClient:
    """
    Async client for Dify Knowledge API.
    
    This client provides comprehensive access to Dify's Knowledge API endpoints,
    including dataset management, document operations, and retrieval functionality.
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.dify.ai/v1",
        timeout: float = 30.0,
        max_retries: int = 3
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
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries
        self._client: Optional[AsyncClient] = None
    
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
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
            )
        return self._client
    
    def _get_headers(self) -> Dict[str, str]:
        """Get default headers for API requests."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "DifyClient/1.0.0"
        }
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        json_data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        files: Optional[Dict[str, Any]] = None,
        stream: bool = False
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
                        timeout=self.timeout
                    )
                else:
                    response = await client.request(
                        method=method,
                        url=endpoint,
                        json=json_data,
                        params=params,
                        headers=headers,
                        timeout=self.timeout
                    )
                
                response.raise_for_status()
                
                if stream:
                    return response
                
                return response.json()
                
            except HTTPStatusError as e:
                if e.response.status_code >= 500 and attempt < self.max_retries:
                    # Retry on server errors
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    continue
                
                try:
                    error_data = e.response.json()
                except:
                    error_data = {"error": e.response.text}
                
                raise DifyAPIError(
                    message=f"API request failed: {e.response.status_code} - {error_data.get('message', e.response.text)}",
                    status_code=e.response.status_code,
                    response=error_data
                )
            
            except RequestError as e:
                if attempt < self.max_retries:
                    await asyncio.sleep(2 ** attempt)
                    continue
                raise DifyAPIError(f"Request failed: {str(e)}")
        
        raise DifyAPIError("Max retries exceeded")
    
    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None
    
    # Dataset Management Methods
    
    async def list_datasets(
        self,
        page: int = 1,
        limit: int = 20,
        keyword: Optional[str] = None,
        tag_ids: Optional[List[str]] = None,
        include_all: bool = False
    ) -> Dict[str, Any]:
        """
        List all datasets (knowledge bases).
        
        Args:
            page: Page number (default: 1)
            limit: Number of items per page (default: 20)
            keyword: Search keyword (optional)
            tag_ids: List of tag IDs to filter by (optional)
            include_all: Whether to include all datasets (default: False)
            
        Returns:
            Dictionary containing datasets and pagination info
        """
        params = {
            "page": page,
            "limit": limit,
            "include_all": str(include_all).lower()
        }
        
        if keyword:
            params["keyword"] = keyword
        if tag_ids:
            params["tag_ids"] = tag_ids
        
        return await self._make_request("GET", "/datasets", params=params)
    
    async def get_dataset(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get a specific dataset by ID.
        
        Args:
            dataset_id: The dataset ID
            
        Returns:
            Dataset information
        """
        return await self._make_request("GET", f"/datasets/{dataset_id}")
    
    async def create_dataset(
        self,
        name: str,
        description: str = "",
        indexing_technique: str = "high_quality",
        permission: str = "only_me",
        provider: str = "vendor",
        embedding_model: Optional[str] = None,
        embedding_model_provider: Optional[str] = None,
        retrieval_model: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new dataset.
        
        Args:
            name: Dataset name (1-40 characters)
            description: Dataset description (max 400 characters)
            indexing_technique: Indexing technique ("high_quality" or "economy")
            permission: Dataset permission ("only_me", "all_team", "partial_team")
            provider: Dataset provider (default: "vendor")
            embedding_model: Embedding model name (optional)
            embedding_model_provider: Embedding model provider (optional)
            retrieval_model: Retrieval model configuration (optional)
            
        Returns:
            Created dataset information
        """
        data = {
            "name": name,
            "description": description,
            "indexing_technique": indexing_technique,
            "permission": permission,
            "provider": provider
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
        retrieval_model: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Update an existing dataset.
        
        Args:
            dataset_id: The dataset ID
            name: New dataset name (optional)
            description: New dataset description (optional)
            indexing_technique: New indexing technique (optional)
            permission: New permission setting (optional)
            embedding_model: New embedding model (optional)
            embedding_model_provider: New embedding model provider (optional)
            retrieval_model: New retrieval model configuration (optional)
            
        Returns:
            Updated dataset information
        """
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
        
        return await self._make_request("PATCH", f"/datasets/{dataset_id}", json_data=data)
    
    async def delete_dataset(self, dataset_id: str) -> None:
        """
        Delete a dataset.
        
        Args:
            dataset_id: The dataset ID to delete
        """
        await self._make_request("DELETE", f"/datasets/{dataset_id}")
    
    # Document Management Methods
    
    async def list_documents(
        self,
        dataset_id: str,
        page: int = 1,
        limit: int = 20,
        keyword: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List documents in a dataset.
        
        Args:
            dataset_id: The dataset ID
            page: Page number (default: 1)
            limit: Number of items per page (default: 20)
            keyword: Search keyword (optional)
            
        Returns:
            Dictionary containing documents and pagination info
        """
        params = {"page": page, "limit": limit}
        if keyword:
            params["keyword"] = keyword
        
        return await self._make_request("GET", f"/datasets/{dataset_id}/documents", params=params)
    
    async def get_document(
        self,
        dataset_id: str,
        document_id: str,
        metadata: str = "all"
    ) -> Dict[str, Any]:
        """
        Get a specific document.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            metadata: Metadata level ("all", "only", "without")
            
        Returns:
            Document information
        """
        params = {"metadata": metadata}
        return await self._make_request("GET", f"/datasets/{dataset_id}/documents/{document_id}", params=params)
    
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
        retrieval_model: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a document from text content.
        
        Args:
            dataset_id: The dataset ID
            name: Document name
            text: Text content
            indexing_technique: Indexing technique (default: "high_quality")
            process_rule: Processing rules (optional)
            doc_form: Document form (default: "text_model")
            doc_language: Document language (default: "English")
            embedding_model: Embedding model (optional)
            embedding_model_provider: Embedding model provider (optional)
            retrieval_model: Retrieval model configuration (optional)
            
        Returns:
            Created document information
        """
        data = {
            "name": name,
            "text": text,
            "indexing_technique": indexing_technique,
            "doc_form": doc_form,
            "doc_language": doc_language
        }
        
        if process_rule:
            data["process_rule"] = process_rule
        if embedding_model:
            data["embedding_model"] = embedding_model
        if embedding_model_provider:
            data["embedding_model_provider"] = embedding_model_provider
        if retrieval_model:
            data["retrieval_model"] = retrieval_model
        
        return await self._make_request("POST", f"/datasets/{dataset_id}/document/create_by_text", json_data=data)
    
    async def create_document_by_file(
        self,
        dataset_id: str,
        file_path: Union[str, Path, BinaryIO],
        filename: Optional[str] = None,
        indexing_technique: str = "high_quality",
        process_rule: Optional[Dict[str, Any]] = None,
        doc_form: str = "text_model",
        doc_language: str = "English",
        embedding_model: Optional[str] = None,
        embedding_model_provider: Optional[str] = None,
        retrieval_model: Optional[Dict[str, Any]] = None,
        original_document_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a document by uploading a file.
        
        Args:
            dataset_id: The dataset ID
            file_path: Path to the file or file-like object
            filename: Filename (optional, inferred from file_path if not provided)
            indexing_technique: Indexing technique (default: "high_quality")
            process_rule: Processing rules (optional)
            doc_form: Document form (default: "text_model")
            doc_language: Document language (default: "English")
            embedding_model: Embedding model (optional)
            embedding_model_provider: Embedding model provider (optional)
            retrieval_model: Retrieval model configuration (optional)
            original_document_id: Original document ID for replacement (optional)
            
        Returns:
            Created document information
        """
        # Prepare form data
        form_data = {
            "indexing_technique": indexing_technique,
            "doc_form": doc_form,
            "doc_language": doc_language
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
                files=files
            )
        finally:
            if isinstance(file_path, (str, Path)) and hasattr(file_obj, 'close'):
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
        retrieval_model: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Update a document with new text content.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            name: New document name (optional)
            text: New text content (optional)
            process_rule: Processing rules (optional)
            doc_form: Document form (default: "text_model")
            doc_language: Document language (default: "English")
            retrieval_model: Retrieval model configuration (optional)
            
        Returns:
            Updated document information
        """
        data = {
            "doc_form": doc_form,
            "doc_language": doc_language
        }
        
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
            json_data=data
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
        retrieval_model: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Update a document by uploading a new file.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            file_path: Path to the file or file-like object
            filename: Filename (optional)
            process_rule: Processing rules (optional)
            doc_form: Document form (default: "text_model")
            doc_language: Document language (default: "English")
            retrieval_model: Retrieval model configuration (optional)
            
        Returns:
            Updated document information
        """
        # Prepare form data
        form_data = {
            "doc_form": doc_form,
            "doc_language": doc_language
        }
        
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
                files=files
            )
        finally:
            if isinstance(file_path, (str, Path)) and hasattr(file_obj, 'close'):
                file_obj.close()
    
    async def delete_document(self, dataset_id: str, document_id: str) -> None:
        """
        Delete a document.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID to delete
        """
        await self._make_request("DELETE", f"/datasets/{dataset_id}/documents/{document_id}")
    
    async def get_document_indexing_status(
        self,
        dataset_id: str,
        batch_id: str
    ) -> Dict[str, Any]:
        """
        Get indexing status for documents in a batch.
        
        Args:
            dataset_id: The dataset ID
            batch_id: The batch ID
            
        Returns:
            Indexing status information
        """
        return await self._make_request("GET", f"/datasets/{dataset_id}/documents/{batch_id}/indexing-status")
    
    # Document Segment Management Methods
    
    async def add_document_segments(
        self,
        dataset_id: str,
        document_id: str,
        segments: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Add segments to a document.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            segments: List of segments to add
            
        Returns:
            Response information
        """
        data = {"segments": segments}
        return await self._make_request("POST", f"/datasets/{dataset_id}/documents/{document_id}/segments", json_data=data)
    
    async def query_document_segments(
        self,
        dataset_id: str,
        document_id: str,
        keyword: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Query segments in a document.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            keyword: Search keyword (optional)
            status: Segment status filter (optional)
            page: Page number (default: 1)
            limit: Number of items per page (default: 20)
            
        Returns:
            Segments information
        """
        params = {"page": page, "limit": limit}
        if keyword:
            params["keyword"] = keyword
        if status:
            params["status"] = status
        
        return await self._make_request("GET", f"/datasets/{dataset_id}/documents/{document_id}/segments", params=params)
    
    async def update_document_segment(
        self,
        dataset_id: str,
        document_id: str,
        segment_id: str,
        segment_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update a document segment.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            segment_id: The segment ID
            segment_data: New segment data
            
        Returns:
            Updated segment information
        """
        data = {"segment": segment_data}
        return await self._make_request("POST", f"/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}", json_data=data)
    
    async def delete_document_segment(
        self,
        dataset_id: str,
        document_id: str,
        segment_id: str
    ) -> None:
        """
        Delete a document segment.
        
        Args:
            dataset_id: The dataset ID
            document_id: The document ID
            segment_id: The segment ID to delete
        """
        await self._make_request("DELETE", f"/datasets/{dataset_id}/documents/{document_id}/segments/{segment_id}")
    
    # Batch Operations
    
    async def batch_update_document_status(
        self,
        dataset_id: str,
        document_ids: List[str],
        action: str
    ) -> Dict[str, Any]:
        """
        Batch update document status.
        
        Args:
            dataset_id: The dataset ID
            document_ids: List of document IDs
            action: Action to perform ("enable", "disable", "archive", "un_archive")
            
        Returns:
            Response information
        """
        data = {"document_ids": document_ids}
        return await self._make_request("PATCH", f"/datasets/{dataset_id}/documents/status/{action}", json_data=data)
    
    # Tag Management Methods
    
    async def list_dataset_tags(self, dataset_id: str) -> Dict[str, Any]:
        """
        List all dataset tags.
        
        Args:
            dataset_id: The dataset ID
            
        Returns:
            List of tags
        """
        return await self._make_request("GET", f"/datasets/{dataset_id}/tags")
    
    async def create_dataset_tag(self, dataset_id: str, name: str) -> Dict[str, Any]:
        """
        Create a new dataset tag.
        
        Args:
            dataset_id: The dataset ID
            name: Tag name (1-50 characters)
            
        Returns:
            Created tag information
        """
        data = {"name": name}
        return await self._make_request("POST", f"/datasets/{dataset_id}/tags", json_data=data)
    
    async def update_dataset_tag(
        self,
        dataset_id: str,
        tag_id: str,
        name: str
    ) -> Dict[str, Any]:
        """
        Update a dataset tag.
        
        Args:
            dataset_id: The dataset ID
            tag_id: The tag ID
            name: New tag name
            
        Returns:
            Updated tag information
        """
        data = {"tag_id": tag_id, "name": name}
        return await self._make_request("PATCH", f"/datasets/{dataset_id}/tags", json_data=data)
    
    async def delete_dataset_tag(self, dataset_id: str, tag_id: str) -> None:
        """
        Delete a dataset tag.
        
        Args:
            dataset_id: The dataset ID
            tag_id: The tag ID to delete
        """
        data = {"tag_id": tag_id}
        await self._make_request("DELETE", f"/datasets/{dataset_id}/tags", json_data=data)
    
    async def bind_dataset_tags(
        self,
        dataset_id: str,
        tag_ids: List[str],
        target_id: str
    ) -> None:
        """
        Bind tags to a dataset.
        
        Args:
            dataset_id: The dataset ID
            tag_ids: List of tag IDs to bind
            target_id: Target dataset ID
        """
        data = {"tag_ids": tag_ids, "target_id": target_id}
        await self._make_request("POST", f"/datasets/{dataset_id}/tags/binding", json_data=data)
    
    async def unbind_dataset_tag(
        self,
        dataset_id: str,
        tag_id: str,
        target_id: str
    ) -> None:
        """
        Unbind a tag from a dataset.
        
        Args:
            dataset_id: The dataset ID
            tag_id: The tag ID to unbind
            target_id: Target dataset ID
        """
        data = {"tag_id": tag_id, "target_id": target_id}
        await self._make_request("POST", f"/datasets/{dataset_id}/tags/unbinding", json_data=data)
    
    async def get_dataset_tag_bindings(self, dataset_id: str) -> Dict[str, Any]:
        """
        Get tags bound to a specific dataset.
        
        Args:
            dataset_id: The dataset ID
            
        Returns:
            List of bound tags
        """
        return await self._make_request("GET", f"/datasets/{dataset_id}/tags")


# Convenience function for quick usage
async def create_dify_client(api_key: str, base_url: str = "https://api.dify.ai/v1") -> DifyClient:
    """
    Create and return a Dify client instance.
    
    Args:
        api_key: Your Dify API key
        base_url: Base URL for the Dify API
        
    Returns:
        DifyClient instance
    """
    return DifyClient(api_key=api_key, base_url=base_url)
