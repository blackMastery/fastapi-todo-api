#!/usr/bin/env python3
"""
Simple API testing script for the Todo API with authentication
"""

import requests
import json
from datetime import datetime, timedelta
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_api():
    """Test the API endpoints"""
    print("🧪 Testing Todo API with Authentication")
    print("=" * 50)
    
    # Generate unique username
    timestamp = int(time.time())
    username = f"testuser_{timestamp}"
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test user registration
    print(f"\n2. Testing user registration for '{username}'...")
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        if response.status_code == 201:
            print("✅ User registration successful")
            user = response.json()
            print(f"   User ID: {user['id']}")
        else:
            print(f"❌ User registration failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ User registration error: {e}")
        return False
    
    # Test user login
    print("\n3. Testing user login...")
    login_data = {
        "username": username,
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            print("✅ User login successful")
            token_data = response.json()
            access_token = token_data['access_token']
            print(f"   Token: {access_token[:20]}...")
        else:
            print(f"❌ User login failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ User login error: {e}")
        return False
    
    # Set up headers for authenticated requests
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Test getting current user
    print("\n4. Testing get current user...")
    try:
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        if response.status_code == 200:
            print("✅ Get current user successful")
            user = response.json()
            print(f"   Username: {user['username']}")
            print(f"   Email: {user['email']}")
        else:
            print(f"❌ Get current user failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Get current user error: {e}")
        return False
    
    # Test creating a todo
    print("\n5. Testing create todo...")
    todo_data = {
        "title": "Test Todo from API",
        "description": "This is a test todo created via API",
        "priority": "high",
        "due_date": (datetime.utcnow() + timedelta(days=1)).isoformat(),
        "tags": ["test", "api", "automation"]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/todos", json=todo_data, headers=headers)
        if response.status_code == 201:
            print("✅ Create todo successful")
            todo = response.json()
            todo_id = todo['id']
            print(f"   Todo ID: {todo_id}")
            print(f"   Title: {todo['title']}")
        else:
            print(f"❌ Create todo failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Create todo error: {e}")
        return False
    
    # Test getting all todos
    print("\n6. Testing get all todos...")
    try:
        response = requests.get(f"{BASE_URL}/todos", headers=headers)
        if response.status_code == 200:
            print("✅ Get all todos successful")
            todos = response.json()
            print(f"   Found {len(todos)} todos")
        else:
            print(f"❌ Get all todos failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Get all todos error: {e}")
        return False
    
    # Test updating a todo
    print("\n7. Testing update todo...")
    update_data = {
        "status": "in_progress",
        "description": "Updated description via API"
    }
    
    try:
        response = requests.put(f"{BASE_URL}/todos/{todo_id}", json=update_data, headers=headers)
        if response.status_code == 200:
            print("✅ Update todo successful")
            todo = response.json()
            print(f"   Status: {todo['status']}")
            print(f"   Description: {todo['description']}")
        else:
            print(f"❌ Update todo failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Update todo error: {e}")
        return False
    
    # Test getting statistics
    print("\n8. Testing get statistics...")
    try:
        response = requests.get(f"{BASE_URL}/todos/stats/overview", headers=headers)
        if response.status_code == 200:
            print("✅ Get statistics successful")
            stats = response.json()
            print(f"   Total todos: {stats['total_todos']}")
            print(f"   Completed: {stats['completed_todos']}")
            print(f"   Pending: {stats['pending_todos']}")
            print(f"   In progress: {stats['in_progress_todos']}")
        else:
            print(f"❌ Get statistics failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Get statistics error: {e}")
        return False
    
    # Test completing a todo
    print("\n9. Testing complete todo...")
    try:
        response = requests.patch(f"{BASE_URL}/todos/{todo_id}/complete", headers=headers)
        if response.status_code == 200:
            print("✅ Complete todo successful")
            todo = response.json()
            print(f"   Status: {todo['status']}")
        else:
            print(f"❌ Complete todo failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Complete todo error: {e}")
        return False
    
    # Test deleting a todo
    print("\n10. Testing delete todo...")
    try:
        response = requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers)
        if response.status_code == 204:
            print("✅ Delete todo successful")
        else:
            print(f"❌ Delete todo failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Delete todo error: {e}")
        return False
    
    print("\n🎉 All API tests passed successfully!")
    return True

if __name__ == "__main__":
    success = test_api()
    if not success:
        print("\n❌ Some tests failed. Please check the API server is running.")
        exit(1)
