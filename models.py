from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime, timedelta
from enum import Enum
from sqlalchemy.orm import Session
from database import TodoModel, UserModel, get_password_hash, verify_password, create_access_token, verify_token
import uuid

class TodoStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class TodoPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

# User models
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    email: EmailStr = Field(..., description="Email address")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password")

class UserLogin(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")

class User(UserBase):
    id: str = Field(..., description="Unique user identifier")
    is_active: bool = Field(..., description="User active status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True
        
    @classmethod
    def from_orm(cls, obj):
        # Create a copy of the object to avoid modifying the original
        obj_dict = {
            'username': obj.username,
            'email': obj.email,
            'is_active': obj.is_active,
            'created_at': obj.created_at,
            'updated_at': obj.updated_at,
            'id': str(obj.id) if obj.id else None
        }
        return cls(**obj_dict)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None

# Todo models
class TodoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Todo title")
    description: Optional[str] = Field(None, max_length=1000, description="Todo description")
    priority: TodoPriority = Field(TodoPriority.MEDIUM, description="Todo priority level")
    due_date: Optional[datetime] = Field(None, description="Due date for the todo")
    tags: List[str] = Field(default_factory=list, description="Tags for categorizing todos")

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[TodoStatus] = None
    priority: Optional[TodoPriority] = None
    due_date: Optional[datetime] = None
    tags: Optional[List[str]] = None

class Todo(TodoBase):
    id: str = Field(..., description="Unique todo identifier")
    user_id: str = Field(..., description="User ID who owns this todo")
    status: TodoStatus = Field(TodoStatus.PENDING, description="Current status of the todo")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")

    class Config:
        from_attributes = True
        
    @classmethod
    def from_orm(cls, obj):
        # Create a copy of the object to avoid modifying the original
        obj_dict = {
            'title': obj.title,
            'description': obj.description,
            'priority': TodoPriority(obj.priority) if obj.priority else TodoPriority.MEDIUM,
            'due_date': obj.due_date,
            'tags': obj.tags or [],
            'status': TodoStatus(obj.status) if obj.status else TodoStatus.PENDING,
            'created_at': obj.created_at,
            'updated_at': obj.updated_at,
            'completed_at': obj.completed_at,
            'id': str(obj.id) if obj.id else None,
            'user_id': str(obj.user_id) if obj.user_id else None
        }
        return cls(**obj_dict)

# User operations
def create_user(db: Session, user_data: UserCreate) -> User:
    """Create a new user in the database"""
    # Check if username already exists
    existing_user = db.query(UserModel).filter(UserModel.username == user_data.username).first()
    if existing_user:
        raise ValueError("Username already registered")
    
    # Check if email already exists
    existing_email = db.query(UserModel).filter(UserModel.email == user_data.email).first()
    if existing_email:
        raise ValueError("Email already registered")
    
    # Hash the password
    hashed_password = get_password_hash(user_data.password)
    
    # Create user
    db_user = UserModel(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return User.from_orm(db_user)

def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get a user by username from the database"""
    db_user = db.query(UserModel).filter(UserModel.username == username).first()
    if db_user:
        return User.from_orm(db_user)
    return None

def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    """Authenticate a user with username and password"""
    user = get_user_by_username(db, username)
    if not user:
        return None
    
    # Get the user model to access hashed_password
    db_user = db.query(UserModel).filter(UserModel.username == username).first()
    if not verify_password(password, db_user.hashed_password):
        return None
    
    return user

def create_user_token(user: User) -> Token:
    """Create an access token for a user"""
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

def get_current_user(db: Session, token: str) -> Optional[User]:
    """Get current user from JWT token"""
    username = verify_token(token)
    if username is None:
        return None
    return get_user_by_username(db, username)

# Todo operations (now user-specific)
def create_todo(db: Session, todo_data: TodoCreate, user_id: str) -> Todo:
    """Create a new todo in the database for a specific user"""
    db_todo = TodoModel(
        user_id=user_id,
        title=todo_data.title,
        description=todo_data.description,
        priority=todo_data.priority.value,
        due_date=todo_data.due_date,
        tags=todo_data.tags,
        status=TodoStatus.PENDING.value
    )
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return Todo.from_orm(db_todo)

def get_todo(db: Session, todo_id: str, user_id: str) -> Optional[Todo]:
    """Get a todo by ID from the database for a specific user"""
    db_todo = db.query(TodoModel).filter(
        TodoModel.id == todo_id,
        TodoModel.user_id == user_id
    ).first()
    if db_todo:
        return Todo.from_orm(db_todo)
    return None

def get_all_todos(
    db: Session,
    user_id: str,
    status: Optional[TodoStatus] = None,
    priority: Optional[TodoPriority] = None,
    limit: int = 100,
    offset: int = 0
) -> List[Todo]:
    """Get all todos for a specific user with optional filtering and pagination"""
    query = db.query(TodoModel).filter(TodoModel.user_id == user_id)
    
    # Apply filters
    if status:
        query = query.filter(TodoModel.status == status.value)
    if priority:
        query = query.filter(TodoModel.priority == priority.value)
    
    # Apply pagination
    todos = query.offset(offset).limit(limit).all()
    return [Todo.from_orm(todo) for todo in todos]

def update_todo(db: Session, todo_id: str, todo_data: TodoUpdate, user_id: str) -> Optional[Todo]:
    """Update a todo in the database for a specific user"""
    db_todo = db.query(TodoModel).filter(
        TodoModel.id == todo_id,
        TodoModel.user_id == user_id
    ).first()
    if not db_todo:
        return None
    
    # Update fields if provided
    if todo_data.title is not None:
        db_todo.title = todo_data.title
    if todo_data.description is not None:
        db_todo.description = todo_data.description
    if todo_data.status is not None:
        db_todo.status = todo_data.status.value
        # Set completed_at if status is completed
        if todo_data.status == TodoStatus.COMPLETED and db_todo.completed_at is None:
            db_todo.completed_at = datetime.utcnow()
        elif todo_data.status != TodoStatus.COMPLETED:
            db_todo.completed_at = None
    if todo_data.priority is not None:
        db_todo.priority = todo_data.priority.value
    if todo_data.due_date is not None:
        db_todo.due_date = todo_data.due_date
    if todo_data.tags is not None:
        db_todo.tags = todo_data.tags
    
    db.commit()
    db.refresh(db_todo)
    return Todo.from_orm(db_todo)

def delete_todo(db: Session, todo_id: str, user_id: str) -> bool:
    """Delete a todo from the database for a specific user"""
    db_todo = db.query(TodoModel).filter(
        TodoModel.id == todo_id,
        TodoModel.user_id == user_id
    ).first()
    if db_todo:
        db.delete(db_todo)
        db.commit()
        return True
    return False

def get_todos_by_tag(db: Session, tag: str, user_id: str) -> List[Todo]:
    """Get todos by tag from the database for a specific user"""
    todos = db.query(TodoModel).filter(
        TodoModel.user_id == user_id,
        TodoModel.tags.contains([tag])
    ).all()
    return [Todo.from_orm(todo) for todo in todos]

def get_todos_by_date_range(db: Session, start_date: datetime, end_date: datetime, user_id: str) -> List[Todo]:
    """Get todos within a date range from the database for a specific user"""
    todos = db.query(TodoModel).filter(
        TodoModel.user_id == user_id,
        TodoModel.due_date >= start_date,
        TodoModel.due_date <= end_date
    ).all()
    return [Todo.from_orm(todo) for todo in todos]

def get_todos_count(db: Session, user_id: str) -> int:
    """Get total count of todos for a specific user"""
    return db.query(TodoModel).filter(TodoModel.user_id == user_id).count()

def get_todos_by_status_count(db: Session, status: TodoStatus, user_id: str) -> int:
    """Get count of todos by status for a specific user"""
    return db.query(TodoModel).filter(
        TodoModel.user_id == user_id,
        TodoModel.status == status.value
    ).count()

def get_overdue_todos_count(db: Session, user_id: str) -> int:
    """Get count of overdue todos for a specific user"""
    now = datetime.utcnow()
    return db.query(TodoModel).filter(
        TodoModel.user_id == user_id,
        TodoModel.due_date < now,
        TodoModel.status.notin_([TodoStatus.COMPLETED.value, TodoStatus.CANCELLED.value])
    ).count()
