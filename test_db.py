#!/usr/bin/env python3
"""
Test script to verify database connection and authentication features
"""

import sys
import os
from datetime import datetime, timedelta

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import get_db, create_tables, UserModel
from models import (
    TodoCreate, TodoStatus, TodoPriority, create_todo, get_all_todos,
    UserCreate, create_user, authenticate_user, create_user_token
)

def test_database_connection():
    """Test database connection and authentication features"""
    print("🔍 Testing database connection and authentication...")
    
    try:
        # Create tables
        create_tables()
        print("✅ Tables created successfully")
        
        # Get database session
        db = next(get_db())
        
        # Clean up existing test user if it exists
        existing_user = db.query(UserModel).filter(UserModel.username == "testuser").first()
        if existing_user:
            db.delete(existing_user)
            db.commit()
            print("✅ Cleaned up existing test user")
        
        # Test user creation
        test_user_data = UserCreate(
            username="testuser",
            email="test@example.com",
            password="testpassword123"
        )
        
        created_user = create_user(db, test_user_data)
        print(f"✅ User created successfully: {created_user.username}")
        
        # Test user authentication
        authenticated_user = authenticate_user(db, "testuser", "testpassword123")
        if authenticated_user:
            print(f"✅ User authenticated successfully: {authenticated_user.username}")
        else:
            print("❌ User authentication failed")
            return False
        
        # Test token creation
        token = create_user_token(authenticated_user)
        print(f"✅ Access token created: {token.access_token[:20]}...")
        
        # Test creating a todo for the user
        test_todo = TodoCreate(
            title="Test Todo",
            description="This is a test todo for the authenticated user",
            priority=TodoPriority.HIGH,
            due_date=datetime.utcnow() + timedelta(days=1),
            tags=["test", "database", "auth"]
        )
        
        created_todo = create_todo(db, test_todo, authenticated_user.id)
        print(f"✅ Todo created successfully for user: {created_todo.id}")
        
        # Test retrieving todos for the user
        todos = get_all_todos(db, authenticated_user.id)
        print(f"✅ Retrieved {len(todos)} todos for user")
        
        # Test retrieving todos by status
        pending_todos = get_all_todos(db, authenticated_user.id, status=TodoStatus.PENDING)
        print(f"✅ Retrieved {len(pending_todos)} pending todos for user")
        
        print("🎉 All database and authentication tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_database_connection()
    sys.exit(0 if success else 1)
