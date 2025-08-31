# Todo API with Authentication

A comprehensive REST API for managing todos with user authentication and PostgreSQL database.

## Features

- **User Authentication**: JWT-based authentication with username/password
- **User Registration**: Secure user registration with email validation
- **CRUD Operations**: Create, read, update, and delete todos (user-specific)
- **Status Management**: Track todo status (pending, in progress, completed, cancelled)
- **Priority Levels**: Set priority (low, medium, high, urgent)
- **Due Dates**: Set and track due dates for todos
- **Tags**: Categorize todos with tags
- **Search & Filter**: Search by tags, date range, status, and priority
- **Statistics**: Get overview statistics and analytics (user-specific)
- **Pagination**: Support for large datasets
- **PostgreSQL Database**: Persistent data storage with user relationships
- **Auto-generated Documentation**: Interactive API docs with Swagger UI

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- Python 3.8+ (for running the API locally)

### 1. Start PostgreSQL Database

```bash
# Start the PostgreSQL container
docker-compose up -d postgres

# Check if the database is running
docker-compose ps
```

The PostgreSQL database will be available at:
- **Host**: localhost
- **Port**: 5433 (to avoid conflicts with existing PostgreSQL installations)
- **Database**: todo_db
- **Username**: todo_user
- **Password**: todo_password

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Test the Setup

```bash
python test_db.py
```

### 4. Run the API

```bash
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Authentication Flow

### 1. Register a New User
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

### 2. Login to Get Access Token
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "securepassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Use the Token for API Calls
```bash
curl -X GET "http://localhost:8000/todos" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

## API Endpoints

### Health Check
- `GET /health` - Health check endpoint

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get access token
- `GET /auth/me` - Get current user information

### Todo CRUD Operations (Protected)
- `POST /todos` - Create a new todo
- `GET /todos` - Get all todos (with filtering and pagination)
- `GET /todos/{todo_id}` - Get a specific todo
- `PUT /todos/{todo_id}` - Update a todo
- `DELETE /todos/{todo_id}` - Delete a todo

### Todo Status Management (Protected)
- `PATCH /todos/{todo_id}/complete` - Mark todo as completed
- `PATCH /todos/{todo_id}/start` - Mark todo as in progress
- `PATCH /todos/{todo_id}/cancel` - Cancel a todo

### Search & Filter (Protected)
- `GET /todos/search/tag/{tag}` - Search todos by tag
- `GET /todos/search/date-range` - Search todos by date range
- `GET /todos/status/{status}` - Get todos by status
- `GET /todos/priority/{priority}` - Get todos by priority

### Statistics (Protected)
- `GET /todos/stats/overview` - Get overview statistics

## Data Models

### User
- `username` - Unique username (3-50 characters)
- `email` - Valid email address
- `password` - Secure password (min 6 characters)
- `is_active` - User account status

### Todo Status
- `pending` - Todo is waiting to be started
- `in_progress` - Todo is currently being worked on
- `completed` - Todo has been finished
- `cancelled` - Todo has been cancelled

### Todo Priority
- `low` - Low priority
- `medium` - Medium priority (default)
- `high` - High priority
- `urgent` - Urgent priority

## Example Usage

### Complete Authentication Flow

```bash
# 1. Register a user
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "email": "alice@example.com",
    "password": "mypassword123"
  }'

# 2. Login to get token
TOKEN=$(curl -s -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "password": "mypassword123"
  }' | jq -r '.access_token')

# 3. Create a todo
curl -X POST "http://localhost:8000/todos" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write comprehensive documentation for the new feature",
    "priority": "high",
    "due_date": "2024-01-15T17:00:00Z",
    "tags": ["documentation", "project"]
  }'

# 4. Get all todos
curl -X GET "http://localhost:8000/todos" \
  -H "Authorization: Bearer $TOKEN"

# 5. Get user statistics
curl -X GET "http://localhost:8000/todos/stats/overview" \
  -H "Authorization: Bearer $TOKEN"
```

### Using the Interactive Documentation

1. Go to http://localhost:8000/docs
2. Click "Authorize" button
3. Enter your Bearer token: `Bearer your_token_here`
4. Now you can test all protected endpoints directly in the UI

## Query Parameters

### Pagination
- `limit` (int, default: 100, max: 1000) - Number of todos to return
- `offset` (int, default: 0) - Number of todos to skip

### Filtering
- `status` (TodoStatus) - Filter by status
- `priority` (TodoPriority) - Filter by priority

### Date Range Search
- `start_date` (datetime) - Start date for range search
- `end_date` (datetime) - End date for range search

## Docker Commands

### Start Database
```bash
docker-compose up -d postgres
```

### Stop Database
```bash
docker-compose down
```

### View Database Logs
```bash
docker-compose logs postgres
```

### Reset Database
```bash
docker-compose down -v
docker-compose up -d postgres
```

## Project Structure
```
├── main.py              # FastAPI application and endpoints
├── models.py            # Pydantic models and database operations
├── database.py          # SQLAlchemy database configuration
├── requirements.txt     # Python dependencies
├── docker-compose.yml   # Docker Compose configuration
├── init.sql            # Database initialization script
├── test_db.py          # Database and auth testing script
└── README.md           # This file
```

## Environment Variables

The API uses the following environment variables:
- `DATABASE_URL` - PostgreSQL connection string (default: postgresql://todo_user:todo_password@localhost:5433/todo_db)
- `SECRET_KEY` - JWT secret key (default: your-secret-key-change-in-production)

## Security Features

- **Password Hashing**: Passwords are hashed using bcrypt
- **JWT Tokens**: Secure token-based authentication
- **User Isolation**: Each user can only access their own todos
- **Input Validation**: Comprehensive validation for all inputs
- **SQL Injection Protection**: Using SQLAlchemy ORM

## Development

### Adding New Features
1. Update models in `models.py` if needed
2. Add new endpoints in `main.py`
3. Update database schema in `init.sql` if needed
4. Update this README with new endpoint documentation

## Production Considerations

- Use environment variables for database credentials and JWT secret
- Use a strong, unique SECRET_KEY for JWT tokens
- Add rate limiting for authentication endpoints
- Use HTTPS in production
- Consider adding refresh tokens
- Add password reset functionality
- Add email verification
- Set up proper logging and monitoring
- Use connection pooling for database
- Add database migrations with Alembic
