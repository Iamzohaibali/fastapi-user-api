from fastapi import FastAPI, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import random
import time

app = FastAPI(
    title="Optimized Practice User API",
    description="High-performance API with pagination, filtering, and selective loading",
    version="2.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production (e.g., ["http://localhost:3000"])
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# User data model with partial response support
class User(BaseModel):
    id: int
    name: str
    email: str
    age: int
    city: str
    country: str
    occupation: str
    salary: int
    is_active: bool
    join_date: str
    avatar: str

class UserSummary(BaseModel):
    id: int
    name: str
    email: str
    avatar: str
    is_active: bool

class CreateUser(BaseModel):
    name: str
    email: str
    age: int
    city: str
    country: str
    occupation: str
    salary: int

class UpdateUser(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = None
    city: Optional[str] = None
    country: Optional[str] = None
    occupation: Optional[str] = None
    salary: Optional[int] = None
    is_active: Optional[bool] = None

# Response models for pagination
class PaginatedResponse(BaseModel):
    users: List[Any]
    total: int
    page: int
    per_page: int
    total_pages: int
    has_next: bool
    has_prev: bool

# Response model for delete success (updated to return a message for better responsiveness)
class DeleteResponse(BaseModel):
    message: str
    deleted_user_id: int
    timestamp: str

# Sample database with 200 users for better pagination demo
def generate_sample_users(count=200):
    users = []
    cities_countries = [
        ("New York", "USA"), ("London", "UK"), ("Toronto", "Canada"), 
        ("Sydney", "Australia"), ("Madrid", "Spain"), ("Tokyo", "Japan"),
        ("Chicago", "USA"), ("Mexico City", "Mexico"), ("Seoul", "South Korea"),
        ("Paris", "France"), ("Berlin", "Germany"), ("Rome", "Italy"),
        ("Mumbai", "India"), ("São Paulo", "Brazil"), ("Singapore", "Singapore")
    ]
    
    occupations = [
        "Software Engineer", "Product Manager", "Data Analyst", "UX Designer",
        "Marketing Manager", "Frontend Developer", "Backend Developer", 
        "Mobile Developer", "DevOps Engineer", "Full Stack Developer",
        "Data Scientist", "System Administrator", "QA Engineer", "Project Manager"
    ]
    
    first_names = ["John", "Sarah", "Mike", "Emma", "Carlos", "Lisa", "David", 
                  "Maria", "Alex", "Sophie", "James", "Anna", "Robert", "Laura",
                  "Daniel", "Megan", "Kevin", "Rachel", "Jason", "Natalie"]
    
    last_names = ["Smith", "Johnson", "Chen", "Wilson", "Rodriguez", "Tanaka",
                 "Brown", "Garcia", "Kim", "Martin", "Davis", "Anderson",
                 "Thomas", "Lee", "Walker", "Harris", "Clark", "Lewis"]
    
    for i in range(1, count + 1):
        city, country = random.choice(cities_countries)
        users.append(User(
            id=i,
            name=f"{random.choice(first_names)} {random.choice(last_names)}",
            email=f"user{i}@email.com",
            age=random.randint(22, 45),
            city=city,
            country=country,
            occupation=random.choice(occupations),
            salary=random.randint(50000, 120000),
            is_active=random.choice([True, True, True, False]),  # 75% active
            join_date=f"202{random.randint(2, 3)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
            avatar=f"https://i.pravatar.cc/150?img={random.randint(1, 70)}"
        ))
    
    return users

users_db = generate_sample_users(200)

# Helper functions
def get_next_id():
    return max(user.id for user in users_db) + 1

def paginate_users(users_list: List[User], page: int, per_page: int):
    """Helper function for pagination"""
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    total = len(users_list)
    total_pages = (total + per_page - 1) // per_page
    
    return {
        "users": users_list[start_idx:end_idx],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }

# Simulate network delay for realistic loading states
def simulate_loading():
    time.sleep(0.1)  # 100ms delay

# Root endpoint with API info
@app.get("/")
def root():
    """
    Root endpoint providing API overview.
    
    Example Response:
    {
        "message": "Welcome to Optimized User API",
        "features": [
            "Pagination (6 users per page by default)",
            "Selective field loading",
            "Advanced filtering",
            "Search functionality",
            "Performance optimized",
            "Reduced data transfer"
        ],
        "total_users": 200,
        "recommended_usage": "Use 'fields' parameter to load only needed data"
    }
    """
    return {
        "message": "Welcome to Optimized User API",
        "features": [
            "Pagination (6 users per page by default)",
            "Selective field loading",
            "Advanced filtering",
            "Search functionality",
            "Performance optimized",
            "Reduced data transfer"
        ],
        "total_users": len(users_db),
        "recommended_usage": "Use 'fields' parameter to load only needed data"
    }

# Get users with pagination and selective fields
@app.get("/users", response_model=PaginatedResponse)
def get_users(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(6, ge=1, le=50, description="Users per page"),
    fields: str = Query(None, description="Comma-separated fields to return (e.g., 'id,name,email')"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    country: Optional[str] = Query(None, description="Filter by country"),
    min_age: Optional[int] = Query(None, ge=18, le=100, description="Minimum age"),
    max_age: Optional[int] = Query(None, ge=18, le=100, description="Maximum age"),
    min_salary: Optional[int] = Query(None, ge=0, description="Minimum salary"),
    max_salary: Optional[int] = Query(None, ge=0, description="Maximum salary")
):
    """
    Get users with pagination, filtering, and selective field loading.
    Perfect for frontend tables with loading states!
    
    Example Response (full fields, page 1):
    {
        "users": [
            {
                "id": 1,
                "name": "John Smith",
                "email": "user1@email.com",
                "age": 28,
                "city": "New York",
                "country": "USA",
                "occupation": "Software Engineer",
                "salary": 75000,
                "is_active": true,
                "join_date": "2023-05-15",
                "avatar": "https://i.pravatar.cc/150?img=42"
            }
            // ... 5 more users
        ],
        "total": 200,
        "page": 1,
        "per_page": 6,
        "total_pages": 34,
        "has_next": true,
        "has_prev": false
    }
    
    Example Response (selective fields='id,name,email', page 1):
    {
        "users": [
            {
                "id": 1,
                "name": "John Smith",
                "email": "user1@email.com"
            }
            // ... 5 more
        ],
        // ... pagination info
    }
    """
    simulate_loading()  # Realistic loading delay
    
    # Apply filters
    filtered_users = users_db.copy()
    
    if is_active is not None:
        filtered_users = [u for u in filtered_users if u.is_active == is_active]
    
    if country:
        filtered_users = [u for u in filtered_users if u.country.lower() == country.lower()]
    
    if min_age:
        filtered_users = [u for u in filtered_users if u.age >= min_age]
    
    if max_age:
        filtered_users = [u for u in filtered_users if u.age <= max_age]
    
    if min_salary:
        filtered_users = [u for u in filtered_users if u.salary >= min_salary]
    
    if max_salary:
        filtered_users = [u for u in filtered_users if u.salary <= max_salary]
    
    # Paginate
    paginated = paginate_users(filtered_users, page, per_page)
    
    # Selective field loading
    if fields:
        field_list = [field.strip() for field in fields.split(',')]
        filtered_results = []
        for user in paginated["users"]:
            user_dict = user.dict()
            filtered_user = {field: user_dict[field] for field in field_list if field in user_dict}
            filtered_results.append(filtered_user)
        paginated["users"] = filtered_results
    
    return paginated

# Get user summary (lightweight for lists)
@app.get("/users/summary", response_model=PaginatedResponse)
def get_users_summary(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50)
):
    """
    Get lightweight user summary - perfect for user lists and dropdowns
    Only returns id, name, email, avatar, and is_active
    
    Example Response:
    {
        "users": [
            {
                "id": 1,
                "name": "John Smith",
                "email": "user1@email.com",
                "avatar": "https://i.pravatar.cc/150?img=42",
                "is_active": true
            }
            // ... 9 more
        ],
        "total": 200,
        "page": 1,
        "per_page": 10,
        "total_pages": 20,
        "has_next": true,
        "has_prev": false
    }
    """
    simulate_loading()
    
    summary_users = []
    for user in users_db:
        summary_users.append(UserSummary(
            id=user.id,
            name=user.name,
            email=user.email,
            avatar=user.avatar,
            is_active=user.is_active
        ))
    
    return paginate_users(summary_users, page, per_page)

# Get user by ID with selective fields
@app.get("/users/{user_id}")
def get_user(
    user_id: int,
    fields: str = Query(None, description="Comma-separated fields to return")
):
    """
    Get specific user with optional field selection
    
    Example Response (full):
    {
        "id": 1,
        "name": "John Smith",
        "email": "user1@email.com",
        "age": 28,
        "city": "New York",
        "country": "USA",
        "occupation": "Software Engineer",
        "salary": 75000,
        "is_active": true,
        "join_date": "2023-05-15",
        "avatar": "https://i.pravatar.cc/150?img=42"
    }
    
    Example Response (fields='name,email'):
    {
        "name": "John Smith",
        "email": "user1@email.com"
    }
    """
    simulate_loading()
    
    for user in users_db:
        if user.id == user_id:
            if fields:
                field_list = [field.strip() for field in fields.split(',')]
                user_dict = user.dict()
                return {field: user_dict[field] for field in field_list if field in user_dict}
            return user
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"User with ID {user_id} not found"
    )

# Search users with pagination
@app.get("/users/search/{query}", response_model=PaginatedResponse)
def search_users(
    query: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(6, ge=1, le=50),
    fields: str = Query(None)
):
    """
    Search users by name, email, or occupation
    
    Example Response (query="John", page 1):
    {
        "users": [
            // Matching users...
            {
                "id": 1,
                "name": "John Smith",
                // ... other fields
            }
        ],
        "total": 3,
        "page": 1,
        "per_page": 6,
        "total_pages": 1,
        "has_next": false,
        "has_prev": false
    }
    """
    simulate_loading()
    
    query_lower = query.lower()
    matching_users = [
        user for user in users_db 
        if (query_lower in user.name.lower() or 
            query_lower in user.email.lower() or 
            query_lower in user.occupation.lower() or
            query_lower in user.city.lower() or
            query_lower in user.country.lower())
    ]
    
    paginated = paginate_users(matching_users, page, per_page)
    
    if fields:
        field_list = [field.strip() for field in fields.split(',')]
        filtered_results = []
        for user in paginated["users"]:
            user_dict = user.dict()
            filtered_user = {field: user_dict[field] for field in field_list if field in user_dict}
            filtered_results.append(filtered_user)
        paginated["users"] = filtered_results
    
    return paginated

# Get users by country with pagination
@app.get("/users/country/{country}", response_model=PaginatedResponse)
def get_users_by_country(
    country: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(6, ge=1, le=50),
    fields: str = Query(None)
):
    """
    Get users by country with pagination
    
    Example Response (country="USA", page 1):
    {
        "users": [
            // USA users...
        ],
        "total": 10,
        // ... pagination
    }
    """
    simulate_loading()
    
    country_users = [user for user in users_db if user.country.lower() == country.lower()]
    
    if not country_users:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No users found from {country}"
        )
    
    paginated = paginate_users(country_users, page, per_page)
    
    if fields:
        field_list = [field.strip() for field in fields.split(',')]
        filtered_results = []
        for user in paginated["users"]:
            user_dict = user.dict()
            filtered_user = {field: user_dict[field] for field in field_list if field in user_dict}
            filtered_results.append(filtered_user)
        paginated["users"] = filtered_results
    
    return paginated

# Create new user
@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(user: CreateUser):
    """
    Create a new user
    
    Example Request Body:
    {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "age": 30,
        "city": "London",
        "country": "UK",
        "occupation": "Product Manager",
        "salary": 85000
    }
    
    Example Response:
    {
        "id": 201,
        "name": "Jane Doe",
        "email": "jane@example.com",
        "age": 30,
        "city": "London",
        "country": "UK",
        "occupation": "Product Manager",
        "salary": 85000,
        "is_active": true,
        "join_date": "2025-10-24",
        "avatar": "https://i.pravatar.cc/150?img=23"
    }
    """
    simulate_loading()
    
    new_user = User(
        id=get_next_id(),
        name=user.name,
        email=user.email,
        age=user.age,
        city=user.city,
        country=user.country,
        occupation=user.occupation,
        salary=user.salary,
        is_active=True,
        join_date=datetime.now().strftime("%Y-%m-%d"),
        avatar=f"https://i.pravatar.cc/150?img={random.randint(11, 70)}"
    )
    users_db.append(new_user)
    return new_user

# Update user
@app.put("/users/{user_id}", response_model=User)
def update_user(user_id: int, user_update: UpdateUser):
    """
    Update an existing user
    
    Example Request Body (partial update):
    {
        "name": "John Updated",
        "salary": 90000,
        "is_active": false
    }
    
    Example Response:
    {
        "id": 1,
        "name": "John Updated",
        "email": "user1@email.com",
        "age": 28,
        "city": "New York",
        "country": "USA",
        "occupation": "Software Engineer",
        "salary": 90000,
        "is_active": false,
        "join_date": "2023-05-15",
        "avatar": "https://i.pravatar.cc/150?img=42"
    }
    """
    simulate_loading()
    
    for idx, user in enumerate(users_db):
        if user.id == user_id:
            update_data = user_update.dict(exclude_unset=True)
            updated_user = user.copy(update=update_data)
            users_db[idx] = updated_user
            return updated_user
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"User with ID {user_id} not found"
    )

# Delete user
@app.delete("/users/{user_id}", response_model=DeleteResponse, status_code=status.HTTP_200_OK)
def delete_user(user_id: int):
    """
    Delete an existing user
    
    Updated to return a success response for better frontend handling and responsiveness.
    
    Example Response:
    {
        "message": "User deleted successfully",
        "deleted_user_id": 1,
        "timestamp": "2025-10-24T12:00:00"
    }
    """
    simulate_loading()
    
    for idx, user in enumerate(users_db):
        if user.id == user_id:
            deleted_id = user.id
            del users_db[idx]
            return DeleteResponse(
                message="User deleted successfully",
                deleted_user_id=deleted_id,
                timestamp=datetime.now().isoformat()
            )
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"User with ID {user_id} not found"
    )

# Get API statistics (lightweight)
@app.get("/stats")
def get_stats():
    """
    Get lightweight statistics
    
    Example Response:
    {
        "total_users": 200,
        "active_users": 152,
        "countries_count": 15,
        "occupations_count": 14,
        "average_age": 33.5,
        "average_salary": 85200,
        "data_size_kb": 48
    }
    """
    active_users = len([user for user in users_db if user.is_active])
    countries = list(set(user.country for user in users_db))
    occupations = list(set(user.occupation for user in users_db))
    avg_age = sum(user.age for user in users_db) / len(users_db)
    avg_salary = sum(user.salary for user in users_db) / len(users_db)
    
    return {
        "total_users": len(users_db),
        "active_users": active_users,
        "countries_count": len(countries),
        "occupations_count": len(occupations),
        "average_age": round(avg_age, 1),
        "average_salary": round(avg_salary, 0),
        "data_size_kb": len(str(users_db)) // 1024  # Approximate data size
    }
    
    