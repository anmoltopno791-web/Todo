# Todo Application Backend

A complete Flask backend for a Todo management application with JWT authentication.

## Features

- **User Authentication**: Register and login with JWT tokens
- **Todo Management**: Create, read, update, and delete todos
- **Mark as Read**: Mark todos as completed
- **User-Specific Todos**: Each user can only see and manage their own todos
- **Password Security**: Passwords are hashed using Werkzeug
- **CORS Support**: Enable cross-origin requests
- **Error Handling**: Comprehensive error handling and validation
- **Pagination**: Get todos with pagination support
- **Priority Levels**: Set priority for todos (low, normal, high)
- **Due Dates**: Set and track due dates for todos

## Project Structure

```
d:\Todo\
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── models.py              # Database models (User, Todo)
├── auth.py                # Authentication utilities
├── controllers/
│   ├── auth.py            # Authentication routes
│   └── todos.py           # Todo CRUD routes
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## Installation

1. **Clone or download the project**

2. **Create a virtual environment**:

   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

5. **Update `.env` file** (optional):
   - Change `JWT_SECRET_KEY` to a strong secret in production
   - Modify `DATABASE_URL` if needed

## Running the Application

```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Authentication Routes (`/api/auth`)

#### Register User

- **POST** `/api/auth/register`
- **Body**:
  ```json
  {
    "username": "john_doe",
    "email": "john@example.com",
    "password": "password123"
  }
  ```
- **Response**: `201 Created`

#### Login

- **POST** `/api/auth/login`
- **Body**:
  ```json
  {
    "username": "john_doe",
    "password": "password123"
  }
  ```
- **Response**: `200 OK`
  ```json
  {
    "success": true,
    "message": "Login successful",
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": 1,
      "username": "john_doe",
      "email": "john@example.com"
    }
  }
  ```

#### Get Profile

- **GET** `/api/auth/profile` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Response**: `200 OK`

#### Change Password

- **POST** `/api/auth/change-password` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Body**:
  ```json
  {
    "old_password": "password123",
    "new_password": "newpassword456"
  }
  ```

### Todo Routes (`/api/todos`)

#### Get All Todos

- **GET** `/api/todos` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Query Parameters**:
  - `page`: Page number (default: 1)
  - `per_page`: Items per page (default: 10)
  - `is_completed`: Filter by completion status (true/false)
- **Response**: `200 OK`

#### Get Single Todo

- **GET** `/api/todos/<todo_id>` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Response**: `200 OK`

#### Create Todo

- **POST** `/api/todos` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Body**:
  ```json
  {
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "priority": "high",
    "due_date": "2026-04-10T10:00:00"
  }
  ```
- **Response**: `201 Created`

#### Update Todo

- **PUT** `/api/todos/<todo_id>` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Body**: (send only fields you want to update)
  ```json
  {
    "title": "Buy groceries and cook dinner",
    "is_completed": false,
    "priority": "normal"
  }
  ```
- **Response**: `200 OK`

#### Mark Todo as Read/Completed

- **PATCH** `/api/todos/<todo_id>/mark-as-read` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Body** (optional):
  ```json
  {
    "is_completed": true
  }
  ```
- **Response**: `200 OK`

#### Delete Todo

- **DELETE** `/api/todos/<todo_id>` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Response**: `200 OK`

#### Bulk Delete Todos

- **DELETE** `/api/todos/bulk-delete` (requires token)
- **Headers**: `Authorization: Bearer <token>`
- **Body**:
  ```json
  {
    "todo_ids": [1, 2, 3]
  }
  ```
- **Response**: `200 OK`

### Health Check

- **GET** `/api/health`
- **Response**: `200 OK`

## Usage Example with cURL

### Register

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","email":"john@example.com","password":"password123"}'
```

### Login

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"password123"}'
```

### Create Todo (replace TOKEN with actual token)

```bash
curl -X POST http://localhost:5000/api/todos \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{
    "title":"Buy groceries",
    "description":"Milk, eggs, bread",
    "priority":"high"
  }'
```

### Get All Todos

```bash
curl -X GET "http://localhost:5000/api/todos?page=1&per_page=10" \
  -H "Authorization: Bearer TOKEN"
```

### Mark Todo as Completed

```bash
curl -X PATCH http://localhost:5000/api/todos/1/mark-as-read \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{"is_completed":true}'
```

### Delete Todo

```bash
curl -X DELETE http://localhost:5000/api/todos/1 \
  -H "Authorization: Bearer TOKEN"
```

## Database Models

### User Model

- `id`: Integer (Primary Key)
- `username`: String (Unique, Indexed)
- `email`: String (Unique, Indexed)
- `password_hash`: String
- `created_at`: DateTime
- `updated_at`: DateTime
- Relationship: One-to-Many with Todo

### Todo Model

- `id`: Integer (Primary Key)
- `title`: String (Required)
- `description`: Text
- `is_completed`: Boolean (Default: False)
- `user_id`: Integer (Foreign Key)
- `created_at`: DateTime
- `updated_at`: DateTime
- `due_date`: DateTime (Optional)
- `priority`: String (low, normal, high)

## Security Features

1. **Password Hashing**: Passwords are hashed using Werkzeug's security functions
2. **JWT Tokens**: All protected routes require valid JWT tokens
3. **User Isolation**: Users can only access their own todos
4. **Input Validation**: All inputs are validated before processing
5. **Error Messages**: Generic error messages for security

## Environment Variables

- `FLASK_ENV`: Environment mode (development/production)
- `FLASK_APP`: Entry point (app.py)
- `DATABASE_URL`: Database connection string (default: SQLite)
- `JWT_SECRET_KEY`: Secret key for JWT signing (MUST change in production)

## Notes

- Default database is SQLite (`todos.db`)
- For production, use PostgreSQL or MySQL and update `DATABASE_URL`
- Always set `FLASK_ENV=production` in production
- Generate a strong `JWT_SECRET_KEY` for production
- Disable `DEBUG=True` in production

## License

MIT License
