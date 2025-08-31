from fastapi import FastAPI, HTTPException, status, Query, Depends, Header
from fastapi.responses import RedirectResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from database import get_db, create_tables
from models import (
    Todo, TodoCreate, TodoUpdate, TodoStatus, TodoPriority,
    User, UserCreate, UserLogin, Token,
    create_todo, get_todo, get_all_todos, update_todo, delete_todo,
    get_todos_by_tag, get_todos_by_date_range, get_todos_count,
    get_todos_by_status_count, get_overdue_todos_count,
    create_user, authenticate_user, get_current_user, create_user_token
)
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_tables()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Todo API with Authentication",
    description="A comprehensive REST API for managing todos with user authentication",
    version="1.0.0",
    lifespan=lifespan
)

# Security
security = HTTPBearer()

@app.get("/", include_in_schema=False)
def docs_redirect_controller():
    """Redirect root to API documentation"""
    return RedirectResponse(url="/docs", status_code=status.HTTP_303_SEE_OTHER)

@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# Authentication dependency
def get_current_user_dependency(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    user = get_current_user(db, token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

# Authentication endpoints
@app.post("/auth/register", response_model=User, status_code=status.HTTP_201_CREATED, tags=["Authentication"])
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    try:
        return create_user(db, user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@app.post("/auth/login", response_model=Token, tags=["Authentication"])
def login_user(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and get access token"""
    user = authenticate_user(db, user_credentials.username, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return create_user_token(user)

@app.get("/auth/me", response_model=User, tags=["Authentication"])
def get_current_user_info(current_user: User = Depends(get_current_user_dependency)):
    """Get current user information"""
    return current_user

# Todo CRUD endpoints (all protected with authentication)
@app.post("/todos", response_model=Todo, status_code=status.HTTP_201_CREATED, tags=["Todos"])
def create_todo_endpoint(
    todo: TodoCreate, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Create a new todo for the authenticated user"""
    return create_todo(db, todo, current_user.id)

@app.get("/todos", response_model=List[Todo], tags=["Todos"])
def get_todos_endpoint(
    status: Optional[TodoStatus] = Query(None, description="Filter by status"),
    priority: Optional[TodoPriority] = Query(None, description="Filter by priority"),
    limit: int = Query(100, ge=1, le=1000, description="Number of todos to return"),
    offset: int = Query(0, ge=0, description="Number of todos to skip"),
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Get all todos for the authenticated user with optional filtering and pagination"""
    return get_all_todos(db, current_user.id, status=status, priority=priority, limit=limit, offset=offset)

@app.get("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def get_todo_endpoint(
    todo_id: str, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Get a specific todo by ID for the authenticated user"""
    todo = get_todo(db, todo_id, current_user.id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )
    return todo

@app.put("/todos/{todo_id}", response_model=Todo, tags=["Todos"])
def update_todo_endpoint(
    todo_id: str, 
    todo_update: TodoUpdate, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Update a todo for the authenticated user"""
    todo = update_todo(db, todo_id, todo_update, current_user.id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )
    return todo

@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Todos"])
def delete_todo_endpoint(
    todo_id: str, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Delete a todo for the authenticated user"""
    success = delete_todo(db, todo_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )

# Special todo endpoints (protected)
@app.patch("/todos/{todo_id}/complete", response_model=Todo, tags=["Todos"])
def complete_todo_endpoint(
    todo_id: str, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Mark a todo as completed for the authenticated user"""
    todo_update = TodoUpdate(status=TodoStatus.COMPLETED)
    todo = update_todo(db, todo_id, todo_update, current_user.id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )
    return todo

@app.patch("/todos/{todo_id}/start", response_model=Todo, tags=["Todos"])
def start_todo_endpoint(
    todo_id: str, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Mark a todo as in progress for the authenticated user"""
    todo_update = TodoUpdate(status=TodoStatus.IN_PROGRESS)
    todo = update_todo(db, todo_id, todo_update, current_user.id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )
    return todo

@app.patch("/todos/{todo_id}/cancel", response_model=Todo, tags=["Todos"])
def cancel_todo_endpoint(
    todo_id: str, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Cancel a todo for the authenticated user"""
    todo_update = TodoUpdate(status=TodoStatus.CANCELLED)
    todo = update_todo(db, todo_id, todo_update, current_user.id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )
    return todo

# Search and filter endpoints (protected)
@app.get("/todos/search/tag/{tag}", response_model=List[Todo], tags=["Search"])
def search_todos_by_tag(
    tag: str, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Search todos by tag for the authenticated user"""
    return get_todos_by_tag(db, tag, current_user.id)

@app.get("/todos/search/date-range", response_model=List[Todo], tags=["Search"])
def search_todos_by_date_range(
    start_date: datetime = Query(..., description="Start date (ISO format)"),
    end_date: datetime = Query(..., description="End date (ISO format)"),
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Search todos within a date range for the authenticated user"""
    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start date must be before end date"
        )
    return get_todos_by_date_range(db, start_date, end_date, current_user.id)

@app.get("/todos/status/{status}", response_model=List[Todo], tags=["Todos"])
def get_todos_by_status(
    status: TodoStatus, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Get todos by status for the authenticated user"""
    return get_all_todos(db, current_user.id, status=status)

@app.get("/todos/priority/{priority}", response_model=List[Todo], tags=["Todos"])
def get_todos_by_priority(
    priority: TodoPriority, 
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Get todos by priority for the authenticated user"""
    return get_all_todos(db, current_user.id, priority=priority)

# Statistics endpoints (protected)
@app.get("/todos/stats/overview", tags=["Statistics"])
def get_todos_overview(
    current_user: User = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """Get overview statistics of todos for the authenticated user"""
    total_todos = get_todos_count(db, current_user.id)
    completed_todos = get_todos_by_status_count(db, TodoStatus.COMPLETED, current_user.id)
    pending_todos = get_todos_by_status_count(db, TodoStatus.PENDING, current_user.id)
    in_progress_todos = get_todos_by_status_count(db, TodoStatus.IN_PROGRESS, current_user.id)
    cancelled_todos = get_todos_by_status_count(db, TodoStatus.CANCELLED, current_user.id)
    overdue_todos = get_overdue_todos_count(db, current_user.id)
    
    # Priority breakdown
    priority_stats = {}
    for priority in TodoPriority:
        priority_stats[priority.value] = get_todos_by_status_count(db, priority, current_user.id)
    
    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "total_todos": total_todos,
        "completed_todos": completed_todos,
        "pending_todos": pending_todos,
        "in_progress_todos": in_progress_todos,
        "cancelled_todos": cancelled_todos,
        "overdue_todos": overdue_todos,
        "completion_rate": (completed_todos / total_todos * 100) if total_todos > 0 else 0,
        "priority_breakdown": priority_stats
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)