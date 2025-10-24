# Optimized Practice User API

A high-performance FastAPI backend for user management, optimized for frontend integration.

## Local Setup & Run

1. **Install Dependencies**:

pip install -r requirements.txt


2. **Run the Server** (with auto-reload for dev):

uvicorn main:app --reload --host 0.0.0.0 --port 8000


3. **Access the API**:
- Root: `http://localhost:8000`
- Interactive Docs: `http://localhost:8000/docs` (Swagger UI—try endpoints here!)
- ReDoc: `http://localhost:8000/redoc`

## Key Endpoints for Frontend

| Method | Endpoint | Description | Example |
|--------|----------|-------------|---------|
| GET | `/users?page=1&per_page=10&fields=id,name,email&country=USA` | Paginated users with filters & selective fields | Load table data efficiently |
| GET | `/users/summary` | Lightweight summaries (id, name, email, avatar, active) | User lists/dropdowns |
| GET | `/users/{id}?fields=name,email` | Single user with optional fields | Profile views |
| GET | `/users/search/{query}?page=1` | Search by name/email/occupation/city/country | Search bars |
| GET | `/users/country/{country}` | Users by country | Geo-filtered lists |
| POST | `/users` | Create user | JSON body: `{"name": "Jane", "email": "jane@test.com", ...}` |
| PUT | `/users/{id}` | Partial update | JSON body: `{"name": "Updated", "salary": 90000}` |
| DELETE | `/users/{id}` | Delete user | Returns success message/timestamp |
| GET | `/stats` | Quick stats (totals, averages) | Dashboard metrics |

## Tips for Frontend Devs
- **Pagination**: Use `page` & `per_page` for infinite scroll/tables.
- **Selective Loading**: `?fields=id,name,avatar` cuts payload by ~70%.
- **Filtering**: Chain params like `?is_active=true&min_salary=60000&country=USA`.
- **Error Handling**: 404s return `{"detail": "User not found"}`—handle in UI.
- **Avatars**: Uses pravatar.cc—real images for testing.
- **Production**: Set `allow_origins` in CORS to your frontend domain. Deploy with Gunicorn + Uvicorn (e.g., `gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker`).

## Deployment Options
- **Vercel/Heroku**: Use `vercel.json` or Procfile with `uvicorn main:app`.
- **Docker**: See `Dockerfile` example below.
- **AWS/EC2**: Run as systemd service.

### Dockerfile (Optional)