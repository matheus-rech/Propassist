"""
Simple test script to verify the Dify client functionality.

This script tests the basic functionality of the Dify client without
requiring actual API credentials.
"""

import asyncio
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from api.services.dify import DifyClient, DifyAPIError


async def test_client_initialization():
    """Test client initialization and basic properties."""
    print("🧪 Testing client initialization...")
    
    # Test basic initialization
    client = DifyClient(api_key="test-key", base_url="https://api.test.com/v1")
    
    assert client.api_key == "test-key"
    assert client.base_url == "https://api.test.com/v1"
    assert client.timeout == 30.0
    assert client.max_retries == 3
    
    print("✅ Client initialization test passed")
    
    # Test context manager
    async with DifyClient(api_key="test-key") as client:
        assert client.api_key == "test-key"
        assert client.base_url == "https://api.dify.ai/v1"  # Default URL
    
    print("✅ Context manager test passed")


async def test_headers():
    """Test header generation."""
    print("🧪 Testing header generation...")
    
    client = DifyClient(api_key="test-key-123")
    headers = client._get_headers()
    
    expected_headers = {
        "Authorization": "Bearer test-key-123",
        "Content-Type": "application/json",
        "User-Agent": "DifyClient/1.0.0"
    }
    
    assert headers == expected_headers
    print("✅ Header generation test passed")


async def test_error_handling():
    """Test error handling."""
    print("🧪 Testing error handling...")
    
    # Test DifyAPIError
    error = DifyAPIError("Test error", status_code=404, response={"error": "Not found"})
    
    assert str(error) == "Test error"
    assert error.status_code == 404
    assert error.response == {"error": "Not found"}
    
    print("✅ Error handling test passed")


async def test_client_close():
    """Test client closing."""
    print("🧪 Testing client close...")
    
    client = DifyClient(api_key="test-key")
    
    # Client should be None initially
    assert client._client is None
    
    # After ensuring client, it should be created
    await client._ensure_client()
    assert client._client is not None
    
    # After closing, it should be None again
    await client.close()
    assert client._client is None
    
    print("✅ Client close test passed")


async def test_convenience_function():
    """Test the convenience function."""
    print("🧪 Testing convenience function...")
    
    from api.services.dify import create_dify_client
    
    client = await create_dify_client("test-key", "https://api.test.com/v1")
    
    assert isinstance(client, DifyClient)
    assert client.api_key == "test-key"
    assert client.base_url == "https://api.test.com/v1"
    
    await client.close()
    print("✅ Convenience function test passed")


async def test_imports():
    """Test that all imports work correctly."""
    print("🧪 Testing imports...")
    
    try:
        from api.services.dify import DifyClient, DifyAPIError, create_dify_client
        from api.services import DifyClient as ImportedClient, DifyAPIError as ImportedError
        print("✅ All imports successful")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        raise


async def run_all_tests():
    """Run all tests."""
    print("🚀 Running Dify Client Tests")
    print("=" * 40)
    
    try:
        await test_imports()
        await test_client_initialization()
        await test_headers()
        await test_error_handling()
        await test_client_close()
        await test_convenience_function()
        
        print("\n🎉 All tests passed successfully!")
        print("The Dify client is ready to use.")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(run_all_tests())
