# Sentinel AI - Backend Setup and Deployment Guide

## Phase 1: Backend Implementation - COMPLETE ✓

This document covers the complete backend implementation for Sentinel AI, a professional cybersecurity log analysis platform.

## 📋 What's Included in Phase 1

### ✅ Project Structure
```
backend/
├── app/
│   ├── core/              # Core functionality
│   │   ├── config.py     # Application configuration
│   │   ├── security.py   # JWT and password security
│   │   ├── database.py   # MongoDB connection
│   │   └── __init__.py
│   ├── models/           # Database models
│   │   └── __init__.py   # User, Log, Incident, ChatHistory models
│   ├── schemas/          # Pydantic validation models
│   │   └── __init__.py   # All request/response schemas
│   ├── services/         # Business logic
│   │   ├── auth.py       # Authentication service
│   │   ├── log.py        # Log management
│   │   ├── threat_detection.py  # Threat detection engine
│   │   ├── incident.py   # Incident management
│   │   ├── ai.py         # AI analysis service
│   │   ├── report.py     # Report generation
│   │   └── __init__.py
│   ├── routes/           # API endpoints
│   │   ├── auth.py       # /auth routes
│   │   ├── logs.py       # /logs routes
│   │   ├── incidents.py  # /incidents routes
│   │   ├── ai.py         # /ai routes
│   │   ├── reports.py    # /reports routes
│   │   └── __init__.py
│   ├── utils/            # Utility functions
│   ├── main.py           # FastAPI application
│   └── __init__.py
├── uploads/              # Log file storage
├── .env.example          # Configuration template
├── .gitignore            # Git ignore rules
├── conftest.py           # Pytest configuration
├── Dockerfile            # Docker build config
├── docker-compose.yml    # Multi-container setup
├── requirements.txt      # Python dependencies
├── seed_db.py           # Database seeding
└── README.md            # Detailed documentation
```

### ✅ Core Features Implemented

#### 1. **Authentication System**
- User registration with role-based access control (Admin, Analyst)
- JWT-based authentication
- Password hashing with bcrypt
- Token expiration and refresh logic
- User profile management

#### 2. **MongoDB Models**
- **User Model**: Registration, login, profile management
- **Log Model**: Upload, retrieve, search logs
- **Incident Model**: Track detected security incidents
- **Chat History Model**: Store AI conversations

#### 3. **Threat Detection Engine**
Detects and flags:
- Multiple failed login attempts
- Brute-force attack patterns (5+ failures)
- Suspicious IP activity (>10 connections)
- Unauthorized access attempts
- Privilege escalation indicators
- Abnormal login behavior

Each detection includes:
- Threat name and description
- Risk score (0-100)
- Severity level (Critical, High, Medium, Low, Info)
- Evidence and indicators
- Recommended actions

#### 4. **API Endpoints**

**Authentication (/auth)**
- `POST /auth/register` - Create new user account
- `POST /auth/login` - Authenticate and get JWT token
- `GET /auth/me` - Get current user information

**Logs (/logs)**
- `POST /logs/upload` - Upload security log files (.log, .txt, .csv, .json)
- `GET /logs/list` - List user's logs with pagination
- `GET /logs/search` - Search logs with filtering
- `GET /logs/{log_id}` - Get specific log details
- `DELETE /logs/{log_id}` - Delete log and incidents

**Incidents (/incidents)**
- `GET /incidents/list` - List detected incidents
- `GET /incidents/{incident_id}` - Get incident details
- `GET /incidents/stats/dashboard` - Dashboard statistics
- `POST /incidents/{incident_id}/update` - Update incident status
- `DELETE /incidents/{incident_id}` - Delete incident

**AI Analysis (/ai)**
- `POST /ai/analyze` - Analyze log with AI
- `POST /ai/chat` - Chat with AI assistant
- `GET /ai/chat/history/{incident_id}` - Get conversation history

**Reports (/reports)**
- `POST /reports/generate/{incident_id}` - Generate incident report (JSON/PDF)
- `GET /reports/download/{incident_id}/{format}` - Download formatted report

#### 5. **AI Integration**
- OpenAI-compatible API support (gpt-3.5-turbo)
- Fallback to local analysis when API unavailable
- Chat-based incident analysis
- Contextual threat explanations
- Recommendation generation

#### 6. **Report Generation**
- Professional incident reports
- Executive summary
- Threat analysis
- Timeline with indicators
- Recommendations
- Risk assessment
- Export to JSON and PDF formats

## 🚀 Getting Started

### Prerequisites
```
- Python 3.11+
- MongoDB 7.0+
- pip or conda
- Docker & Docker Compose (optional)
- OpenAI API Key (optional, for AI features)
```

### Installation Steps

#### Option 1: Local Development

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Setup environment variables
cp .env.example .env
# Edit .env with your configuration

# 6. Start MongoDB
# Option A: Local installation
mongod --dbpath /path/to/data

# Option B: Docker
docker run -d \
  -p 27017:27017 \
  -e MONGO_INITDB_ROOT_USERNAME=root \
  -e MONGO_INITDB_ROOT_PASSWORD=rootpassword \
  mongo:7.0

# 7. Seed database with sample data
python seed_db.py

# 8. Run development server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Option 2: Docker Compose (Recommended)

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env as needed

# 2. Build and start services
docker-compose up -d

# 3. Initialize database
docker exec sentinel-backend python seed_db.py

# 4. Access API
# Backend: http://localhost:8000
# MongoDB: localhost:27017
```

## 📝 Configuration

### Environment Variables (.env)
```env
# Database
MONGODB_URL=mongodb://root:rootpassword@localhost:27017
DATABASE_NAME=sentinel_ai

# Security
SECRET_KEY=your-super-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI (Optional)
OPENAI_API_KEY=sk-your-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Environment
ENV=development
DEBUG=True
```

## 🧪 Testing the API

### Test User Credentials (After seed_db.py)
```
Admin:    admin@sentinel.ai / admin123
Analyst:  analyst@sentinel.ai / analyst123
```

### Example Requests

#### 1. Register New User
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New User",
    "email": "newuser@sentinel.ai",
    "password": "securepass123",
    "role": "analyst"
  }'
```

#### 2. Login
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "analyst@sentinel.ai",
    "password": "analyst123"
  }'
```

#### 3. Upload Log
```bash
curl -X POST http://localhost:8000/logs/upload \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@security_audit.log"
```

#### 4. Get Dashboard Stats
```bash
curl -X GET http://localhost:8000/incidents/stats/dashboard \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

#### 5. Chat with AI
```bash
curl -X POST http://localhost:8000/ai/chat \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "INCIDENT_ID",
    "message": "What is the risk level of this incident?"
  }'
```

## 📊 Database Schema

### Users Collection
```javascript
{
  _id: ObjectId,
  name: "Security Analyst",
  email: "analyst@company.com",
  password: "$2b$12$...", // bcrypt hash
  role: "analyst", // "admin" or "analyst"
  created_at: ISODate(),
  updated_at: ISODate()
}
```

### Logs Collection
```javascript
{
  _id: ObjectId,
  user_id: "user_object_id",
  filename: "auth_logs_2024.log",
  content: "Failed login from IP...",
  event_type: "suspicious_activity",
  uploaded_at: ISODate(),
  analyzed: true
}
```

### Incidents Collection
```javascript
{
  _id: ObjectId,
  user_id: "user_object_id",
  log_id: "log_object_id",
  severity: "critical",
  description: "Brute force attack detected",
  risk_score: 95,
  event_type: "brute_force",
  source_ip: "192.168.1.100",
  user_account: "admin@company.com",
  timeline: [
    {
      timestamp: ISODate(),
      event: "First failed attempt",
      severity: "low"
    }
  ],
  recommendations: ["Block IP", "Enable MFA"],
  created_at: ISODate(),
  updated_at: ISODate()
}
```

## 🔐 Security Features

1. **Password Security**
   - Bcrypt hashing (cost factor: 12)
   - Minimum 8 characters required
   - Never stored in plaintext

2. **JWT Authentication**
   - Token-based API security
   - 30-minute default expiration
   - Cryptographic signing with HS256

3. **Authorization**
   - User ownership verification
   - Role-based access control
   - API scope validation

4. **Data Validation**
   - Pydantic schema validation
   - Email verification
   - Request sanitization

5. **Error Handling**
   - No sensitive info in errors
   - Standard HTTP status codes
   - Comprehensive logging

## 📚 API Documentation

Interactive documentation available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🐛 Troubleshooting

### MongoDB Connection Issues
```bash
# Check MongoDB is running
mongosh --eval "db.adminCommand('ping')"

# Verify connection string
MONGODB_URL=mongodb://username:password@host:27017/database
```

### JWT Token Errors
```bash
# Token not provided
# Error: "User ID required"
# Solution: Add Authorization header with Bearer token

# Token expired
# Error: "Invalid token"
# Solution: Login again to get new token
```

### File Upload Failures
```bash
# Check file size (max 100MB)
# Supported formats: .log, .txt, .csv, .json
# Ensure proper permissions on uploads/ directory
```

## 🚀 Production Deployment

### Pre-deployment Checklist
- [ ] Change `SECRET_KEY` to secure random string
- [ ] Set `ENV=production` and `DEBUG=False`
- [ ] Configure secure MongoDB connection
- [ ] Set up HTTPS with SSL certificate
- [ ] Configure proper CORS origins
- [ ] Add OpenAI API key if using AI
- [ ] Set up log aggregation
- [ ] Configure automated backups
- [ ] Set up monitoring and alerts

### Docker Production Build
```bash
# Build optimized image
docker build -t sentinel-ai-backend:latest .

# Run with environment variables
docker run -d \
  --name sentinel-backend \
  -e MONGODB_URL="mongodb://user:pass@mongodb:27017" \
  -e SECRET_KEY="your-secure-key" \
  -e ENV="production" \
  -p 8000:8000 \
  sentinel-ai-backend:latest
```

### Health Check
```bash
curl http://localhost:8000/health
# Response: {"status": "healthy", "version": "1.0.0"}
```

## 📈 Performance Optimization

1. **Database Indexes**: Automatically created on startup
2. **Query Pagination**: Default 10 items per page
3. **Connection Pooling**: Reused MongoDB connections
4. **Async Processing**: Non-blocking I/O operations
5. **Caching**: Configuration caching with lru_cache

## 🔄 Next Steps (Phase 2)

After backend completion, Phase 2 will include:
- React + TypeScript frontend
- Vite build configuration
- Tailwind CSS styling
- User dashboard
- Log upload interface
- Incident management UI
- AI chat interface
- Report viewer/export

## 📞 Support

For issues and assistance:
1. Check README.md for detailed documentation
2. Review API docs at `/docs`
3. Check environment variables
4. Verify MongoDB connection
5. Check application logs

## 📄 License

Sentinel AI Platform - Professional Edition

---

**Phase 1 Status**: ✅ COMPLETE

Total lines of code: ~2,500+
Total files: 25+
API endpoints: 20+
Database models: 4
Service modules: 6
