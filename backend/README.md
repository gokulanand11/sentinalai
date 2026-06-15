# Sentinel AI - FastAPI Backend

Professional AI-powered cybersecurity log analysis backend built with FastAPI, MongoDB, and OpenAI integration.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- MongoDB 7.0+
- Docker & Docker Compose (optional)
- OpenAI API Key (optional, for AI features)

### Local Development Setup

1. **Clone and setup environment:**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

2. **Configure MongoDB:**
```bash
# Start MongoDB locally or use Docker:
docker run -d \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=root \
  -e MONGO_INITDB_ROOT_PASSWORD=rootpassword \
  mongo:7.0
```

3. **Initialize database:**
```bash
python seed_db.py
```

4. **Start development server:**
```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server will be available at `http://localhost:8000`

### Docker Compose Setup

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📋 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info

### Logs
- `POST /logs/upload` - Upload security log
- `GET /logs/list` - List logs with pagination
- `GET /logs/search` - Search logs with filters
- `GET /logs/{log_id}` - Get log details
- `DELETE /logs/{log_id}` - Delete log

### Incidents
- `GET /incidents/list` - List incidents
- `GET /incidents/{incident_id}` - Get incident details
- `GET /incidents/stats/dashboard` - Dashboard statistics
- `POST /incidents/{incident_id}/update` - Update incident
- `DELETE /incidents/{incident_id}` - Delete incident

### AI Analysis
- `POST /ai/analyze` - Analyze log with AI
- `POST /ai/chat` - Chat with AI assistant
- `GET /ai/chat/history/{incident_id}` - Get chat history

### Reports
- `POST /reports/generate/{incident_id}` - Generate report (JSON/PDF)
- `GET /reports/download/{incident_id}/{format}` - Download report

## 🔐 Authentication

All protected endpoints require JWT token in header:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/logs/list
```

### Login Example
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "analyst@sentinel.ai",
    "password": "analyst123"
  }'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "_id": "user_id",
    "name": "Security Analyst",
    "email": "analyst@sentinel.ai",
    "role": "analyst"
  }
}
```

## 📊 Database Schema

### Users Collection
```json
{
  "_id": ObjectId,
  "name": "string",
  "email": "string (unique)",
  "password": "hashed_password",
  "role": "admin|analyst",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

### Logs Collection
```json
{
  "_id": ObjectId,
  "user_id": "string",
  "filename": "string",
  "content": "string",
  "event_type": "string",
  "uploaded_at": "datetime",
  "analyzed": "boolean"
}
```

### Incidents Collection
```json
{
  "_id": ObjectId,
  "user_id": "string",
  "log_id": "string",
  "severity": "critical|high|medium|low|info",
  "description": "string",
  "risk_score": "float (0-100)",
  "event_type": "string",
  "source_ip": "string",
  "user_account": "string",
  "timeline": [{
    "timestamp": "datetime",
    "event": "string",
    "severity": "string"
  }],
  "recommendations": ["string"],
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## 🤖 AI Features

### Threat Detection
Automatically detects:
- Multiple failed login attempts
- Brute-force attack patterns
- Suspicious IP activity
- Unauthorized access attempts
- Privilege escalation indicators
- Abnormal login behavior

### AI Analysis
When configured with OpenAI API:
- Analyzes logs using GPT-3.5-turbo
- Identifies security threats
- Generates investigation summaries
- Provides recommendations

### Chat Assistant
- Contextual questions about incidents
- Threat explanations
- Risk assessments
- Incident summaries

## 🔧 Configuration

### Environment Variables (.env)
```env
# Database
MONGODB_URL=mongodb://root:rootpassword@localhost:27017
DATABASE_NAME=sentinel_ai

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI (optional)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-3.5-turbo

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Environment
ENV=development
DEBUG=True
```

## 🧪 Testing

### Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "analyst@sentinel.ai",
    "password": "analyst123"
  }' | jq
```

### Upload Log
```bash
# Create test log
echo "Failed login attempt for user admin@company.com" > test.log

# Upload
curl -X POST http://localhost:8000/logs/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@test.log"
```

### Get Dashboard Stats
```bash
curl -X GET http://localhost:8000/incidents/stats/dashboard \
  -H "Authorization: Bearer YOUR_TOKEN" | jq
```

### Chat with AI
```bash
curl -X POST http://localhost:8000/ai/chat \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "incident_id_here",
    "message": "What suspicious activity was found?"
  }' | jq
```

## 📁 Project Structure

```
backend/
├── app/
│   ├── core/              # Core modules (config, security, database)
│   ├── models/            # MongoDB models and CRUD operations
│   ├── routes/            # API endpoints
│   ├── schemas/           # Pydantic models for validation
│   ├── services/          # Business logic
│   │   ├── auth.py       # Authentication service
│   │   ├── log.py        # Log management
│   │   ├── threat_detection.py  # Threat detection
│   │   ├── incident.py   # Incident management
│   │   ├── ai.py         # AI analysis service
│   │   └── report.py     # Report generation
│   ├── utils/            # Utility functions
│   ├── ai/               # AI-related modules
│   ├── main.py           # FastAPI application
│   └── __init__.py
├── uploads/              # Uploaded log files
├── .env.example          # Environment variables template
├── Dockerfile            # Docker build configuration
├── docker-compose.yml    # Docker compose configuration
├── requirements.txt      # Python dependencies
├── seed_db.py           # Database seeding script
└── README.md            # This file
```

## 🔒 Security Considerations

1. **Secret Key**: Change `SECRET_KEY` in production
2. **CORS**: Configure `CORS_ORIGINS` for your frontend domain
3. **Database**: Use strong MongoDB credentials
4. **API Key**: Store OpenAI API key securely (never commit)
5. **Passwords**: Hashed with bcrypt, minimum 8 characters
6. **JWT**: Tokens expire after configured minutes
7. **HTTPS**: Use HTTPS in production

## 🚨 Error Handling

API returns standard HTTP status codes:

- `200 OK` - Successful request
- `201 Created` - Resource created
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Authentication required/failed
- `403 Forbidden` - Access denied
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

Error response format:
```json
{
  "error": "Error message",
  "status_code": 400
}
```

## 📚 API Documentation

Interactive API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤝 Development

### Running Tests
```bash
# With pytest (add to requirements-dev.txt)
pytest tests/ -v
```

### Code Quality
```bash
# Format code
black app/

# Lint
flake8 app/

# Type checking
mypy app/
```

## 📦 Deployment

### Production Checklist
- [ ] Change `SECRET_KEY`
- [ ] Set `ENV=production` and `DEBUG=False`
- [ ] Configure secure MongoDB connection
- [ ] Set up HTTPS
- [ ] Configure CORS properly
- [ ] Add OpenAI API key if using AI features
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy

### Docker Deployment
```bash
docker build -t sentinel-ai-backend .
docker run -d \
  -e MONGODB_URL=mongodb://... \
  -e SECRET_KEY=your-secret \
  -p 8000:8000 \
  sentinel-ai-backend
```

## 📝 License

This project is part of Sentinel AI platform.

## 🆘 Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review logs in `docker-compose logs`
3. Verify MongoDB connection
4. Check environment variables in `.env`

## 🔄 Updates

Check [GitHub Releases](https://github.com/yourorg/sentinel-ai) for updates.
