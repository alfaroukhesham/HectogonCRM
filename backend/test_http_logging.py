"""
Test script for HTTP request logging functionality.
This script tests the HTTP logging middleware and service.
"""

import asyncio
import json
from fastapi.testclient import TestClient
from app.main import app

# Create test client
client = TestClient(app)

def test_http_logging():
    """Test HTTP request logging functionality."""
    
    print("Testing HTTP Request Logging...")
    
    # Test 1: Simple GET request (no dependencies)
    print("\n1. Testing GET request to root endpoint...")
    response = client.get("/")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 2: Health check endpoint (no dependencies)
    print("\n2. Testing health check endpoint...")
    response = client.get("/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 3: Redis info endpoint (no dependencies)
    print("\n3. Testing Redis info endpoint...")
    response = client.get("/redis-info")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test 4: Request with query parameters (simple endpoint)
    print("\n4. Testing GET request with query parameters...")
    response = client.get("/?test=value&another=param")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    print("\nHTTP logging tests completed!")
    print("Check your MongoDB 'http_request_logs' collection to see the logged requests.")
    print("\nTo check the logs in MongoDB:")
    print("1. Connect to MongoDB: mongosh")
    print("2. Switch to database: use tiny_crm")
    print("3. View logs: db.http_request_logs.find().pretty()")
    print("4. Count logs: db.http_request_logs.countDocuments()")

if __name__ == "__main__":
    test_http_logging()
