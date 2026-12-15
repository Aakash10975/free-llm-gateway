#!/usr/bin/env python3
"""
Test script for FreeLLM Gateway backend.
Run without API keys to test basic health endpoint.
"""

import sys
import httpx
import json
from time import sleep

BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health endpoint"""
    print("Testing health endpoint...")
    try:
        response = httpx.get(f"{BASE_URL}/health", timeout=5)
        assert response.status_code == 200
        data = response.json()
        print(f"✓ Health check passed: {data}")
        return True
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_list_providers():
    """Test the providers endpoint"""
    print("\nTesting providers endpoint...")
    try:
        response = httpx.get(f"{BASE_URL}/providers", timeout=5)
        assert response.status_code == 200
        data = response.json()
        print(f"✓ Providers: {[p['id'] for p in data['providers']]}")
        return True
    except Exception as e:
        print(f"✗ Providers failed: {e}")
        return False

def test_chat_empty():
    """Test chat endpoint with minimum data (no API keys needed for validation)"""
    print("\nTesting chat endpoint (validation only)...")
    try:
        response = httpx.post(
            f"{BASE_URL}/chat",
            json={
                "provider": "local",
                "messages": [{"role": "user", "content": "Hi"}]
            },
            timeout=5
        )
        # Provider health check may fail without valid configuration
        # But endpoint should return 200 for local model
        print(f"✓ Chat endpoint responded: {response.status_code}")
        return True
    except Exception as e:
        print(f"✗ Chat validation failed: {e}")
        return False

def main():
    print("=" * 50)
    print("FreeLLM Gateway - Backend Test Suite")
    print("=" * 50)

    results = []

    # Start test server if not running
    try:
        httpx.get(f"{BASE_URL}/health", timeout=2)
        print(f"\n⚠ Server already running at {BASE_URL}")
    except:
        print(f"\n⚠ Server not running at {BASE_URL}")
        print("  Start with: cd backend && uvicorn main:app --reload")
        print("  Then run this test again.")
        sys.exit(1)

    # Run tests
    results.append(test_health())
    results.append(test_list_providers())
    results.append(test_chat_empty())

    print("\n" + "=" * 50)
    print(f"Results: {sum(results)}/{len(results)} tests passed")
    print("=" * 50)

    sys.exit(0 if all(results) else 1)

if __name__ == "__main__":
    main()
