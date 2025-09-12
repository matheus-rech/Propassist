"""
Example usage of the Dify Knowledge API Client.

This script demonstrates how to use the DifyClient for various RAG operations
including dataset management, document operations, and retrieval.
"""

import asyncio
import os
from pathlib import Path

from api.services.dify import DifyClient, DifyAPIError


async def main():
    """Main example function demonstrating Dify client usage."""
    
    # Initialize the client
    # Replace with your actual API key
    api_key = os.getenv("DIFY_API_KEY", "your-api-key-here")
    base_url = os.getenv("DIFY_BASE_URL", "https://api.dify.ai/v1")
    
    # Create client instance
    client = DifyClient(api_key=api_key, base_url=base_url)
    
    try:
        print("🚀 Dify Knowledge API Client Example")
        print("=" * 50)
        
        # Example 1: List all datasets
        print("\n📚 Listing all datasets...")
        try:
            datasets = await client.list_datasets(page=1, limit=10)
            print(f"Found {len(datasets.get('data', []))} datasets")
            for dataset in datasets.get('data', []):
                print(f"  - {dataset['name']} (ID: {dataset['id']})")
        except DifyAPIError as e:
            print(f"Error listing datasets: {e}")
        
        # Example 2: Create a new dataset
        print("\n🆕 Creating a new dataset...")
        try:
            new_dataset = await client.create_dataset(
                name="Example Knowledge Base",
                description="A sample knowledge base for demonstration",
                indexing_technique="high_quality",
                permission="only_me"
            )
            dataset_id = new_dataset['id']
            print(f"Created dataset: {new_dataset['name']} (ID: {dataset_id})")
        except DifyAPIError as e:
            print(f"Error creating dataset: {e}")
            # Use an existing dataset if creation fails
            if 'datasets' in locals() and datasets.get('data'):
                dataset_id = datasets['data'][0]['id']
                print(f"Using existing dataset: {dataset_id}")
            else:
                print("No datasets available. Please create one manually.")
                return
        
        # Example 3: Add a document by text
        print("\n📄 Adding a document by text...")
        try:
            document = await client.create_document_by_text(
                dataset_id=dataset_id,
                name="Sample Document",
                text="""
                This is a sample document for the Dify Knowledge Base.
                
                Dify is an open-source LLM application development platform.
                It provides a comprehensive set of tools for building AI applications
                including knowledge bases, workflows, and chat applications.
                
                Key features of Dify include:
                - Knowledge base management
                - Workflow automation
                - Multi-model support
                - API integration
                - User-friendly interface
                """,
                indexing_technique="high_quality"
            )
            document_id = document['document']['id']
            print(f"Created document: {document['document']['name']} (ID: {document_id})")
        except DifyAPIError as e:
            print(f"Error creating document: {e}")
            return
        
        # Example 4: List documents in the dataset
        print("\n📋 Listing documents in the dataset...")
        try:
            documents = await client.list_documents(dataset_id=dataset_id)
            print(f"Found {len(documents.get('data', []))} documents")
            for doc in documents.get('data', []):
                print(f"  - {doc['name']} (Status: {doc['indexing_status']})")
        except DifyAPIError as e:
            print(f"Error listing documents: {e}")
        
        # Example 5: Get document details
        print("\n🔍 Getting document details...")
        try:
            doc_details = await client.get_document(
                dataset_id=dataset_id,
                document_id=document_id,
                metadata="all"
            )
            print(f"Document: {doc_details['name']}")
            print(f"Status: {doc_details['indexing_status']}")
            print(f"Tokens: {doc_details.get('tokens', 'N/A')}")
            print(f"Segments: {doc_details.get('segment_count', 'N/A')}")
        except DifyAPIError as e:
            print(f"Error getting document details: {e}")
        
        # Example 6: Check indexing status
        print("\n⏳ Checking indexing status...")
        try:
            batch_id = document.get('batch', {}).get('id')
            if batch_id:
                status = await client.get_document_indexing_status(
                    dataset_id=dataset_id,
                    batch_id=batch_id
                )
                print("Indexing status:")
                for doc_status in status.get('data', []):
                    print(f"  - Document {doc_status['id']}: {doc_status['indexing_status']}")
                    if doc_status.get('completed_segments') is not None:
                        print(f"    Progress: {doc_status['completed_segments']}/{doc_status['total_segments']} segments")
        except DifyAPIError as e:
            print(f"Error checking indexing status: {e}")
        
        # Example 7: Add segments to a document
        print("\n📝 Adding segments to document...")
        try:
            segments = [
                {
                    "content": "Dify is an open-source LLM application development platform.",
                    "answer": "Dify is a platform for building AI applications with large language models.",
                    "keywords": ["dify", "llm", "platform", "open-source"]
                },
                {
                    "content": "Key features include knowledge base management and workflow automation.",
                    "answer": "Dify provides tools for managing knowledge bases and automating workflows.",
                    "keywords": ["knowledge base", "workflow", "automation", "features"]
                }
            ]
            
            await client.add_document_segments(
                dataset_id=dataset_id,
                document_id=document_id,
                segments=segments
            )
            print(f"Added {len(segments)} segments to the document")
        except DifyAPIError as e:
            print(f"Error adding segments: {e}")
        
        # Example 8: Query segments
        print("\n🔍 Querying document segments...")
        try:
            segments = await client.query_document_segments(
                dataset_id=dataset_id,
                document_id=document_id,
                keyword="dify"
            )
            print(f"Found {len(segments.get('data', []))} segments matching 'dify'")
            for segment in segments.get('data', []):
                print(f"  - {segment.get('content', '')[:100]}...")
        except DifyAPIError as e:
            print(f"Error querying segments: {e}")
        
        # Example 9: Create a document from file (if file exists)
        print("\n📁 Creating document from file...")
        sample_file = Path("sample_document.txt")
        try:
            # Create a sample file
            sample_file.write_text("""
            This is a sample file for Dify Knowledge Base.
            
            It demonstrates how to upload files to create documents.
            The file can contain various types of content including:
            - Text documents
            - Markdown files
            - PDFs (if supported)
            - Other supported formats
            
            Dify will process this file and extract relevant information
            for the knowledge base.
            """)
            
            file_document = await client.create_document_by_file(
                dataset_id=dataset_id,
                file_path=sample_file,
                filename="sample_document.txt"
            )
            print(f"Created document from file: {file_document['document']['name']}")
            
            # Clean up the sample file
            sample_file.unlink()
            
        except DifyAPIError as e:
            print(f"Error creating document from file: {e}")
        except Exception as e:
            print(f"Error with file operations: {e}")
        
        # Example 10: Tag management
        print("\n🏷️ Managing dataset tags...")
        try:
            # Create a tag
            tag = await client.create_dataset_tag(
                dataset_id=dataset_id,
                name="example-tag"
            )
            print(f"Created tag: {tag['name']} (ID: {tag['id']})")
            
            # List tags
            tags = await client.list_dataset_tags(dataset_id=dataset_id)
            print(f"Dataset has {len(tags.get('data', []))} tags")
            
        except DifyAPIError as e:
            print(f"Error managing tags: {e}")
        
        print("\n✅ Example completed successfully!")
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    
    finally:
        # Always close the client
        await client.close()
        print("\n🔒 Client connection closed.")


async def cleanup_example():
    """Example of cleanup operations."""
    api_key = os.getenv("DIFY_API_KEY", "your-api-key-here")
    base_url = os.getenv("DIFY_BASE_URL", "https://api.dify.ai/v1")
    
    async with DifyClient(api_key=api_key, base_url=base_url) as client:
        try:
            # List datasets
            datasets = await client.list_datasets()
            
            # Clean up example datasets (be careful!)
            for dataset in datasets.get('data', []):
                if dataset['name'].startswith('Example'):
                    print(f"Deleting example dataset: {dataset['name']}")
                    await client.delete_dataset(dataset['id'])
                    
        except DifyAPIError as e:
            print(f"Error during cleanup: {e}")


if __name__ == "__main__":
    print("Starting Dify Knowledge API Client examples...")
    print("Make sure to set DIFY_API_KEY environment variable with your API key.")
    print()
    
    # Run the main example
    asyncio.run(main())
    
    # Uncomment the line below to run cleanup (be careful!)
    # asyncio.run(cleanup_example())
