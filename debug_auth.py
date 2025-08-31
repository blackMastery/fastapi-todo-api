#!/usr/bin/env python3
"""
Debug script to test authentication directly
"""

import sys
import os
from datetime import datetime, timedelta

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import get_db, create_tables, UserModel
from models import (
    UserCreate, create_user, authenticate_user, create_user_token
)

def debug_auth():
    """Debug authentication issues"""
    print("🔍 Debugging authentication...")
    
    try:
        # Create tables
        create_tables()
        print("✅ Tables created successfully")
        
        # Get database session
        db = next(get_db())
        
        # Clean up existing test user if it exists
        existing_user = db.query(UserModel).filter(UserModel.username == "debuguser").first()
        if existing_user:
            db.delete(existing_user)
            db.commit()
            print("✅ Cleaned up existing debug user")
        
        # Test user creation
        test_user_data = UserCreate(
            username="debuguser",
            email="debug@example.com",
            password="debugpassword123"
        )
        
        created_user = create_user(db, test_user_data)
        print(f"✅ User created successfully: {created_user.username}")
        print(f"   User ID: {created_user.id}")
        
        # Test user authentication
        print("\n🔍 Testing authentication...")
        authenticated_user = authenticate_user(db, "debuguser", "debugpassword123")
        if authenticated_user:
            print(f"✅ User authenticated successfully: {authenticated_user.username}")
            print(f"   User ID: {authenticated_user.id}")
        else:
            print("❌ User authentication failed")
            return False
        
        # Test token creation
        print("\n🔍 Testing token creation...")
        try:
            token = create_user_token(authenticated_user)
            print(f"✅ Access token created: {token.access_token[:20]}...")
            print(f"   Token type: {token.token_type}")
        except Exception as e:
            print(f"❌ Token creation failed: {e}")
            return False
        
        print("\n🎉 Authentication debug completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = debug_auth()
    sys.exit(0 if success else 1)
