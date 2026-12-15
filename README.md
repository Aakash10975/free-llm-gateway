# 🚀 FreeLLM Gateway

A unified API gateway for multiple LLM providers, built as an open source contribution to showcase engineering skills.

## Features

- **Multi-Provider Support**: OpenAI, Anthropic, HuggingFace, and Local models
- **RESTful API**: FastAPI-powered backend with comprehensive endpoints
- **React Dashboard**: Modern, responsive UI for chat and monitoring
- **Usage Tracking**: Built-in stats and analytics (replace with Redis for production)
- **Health Checks**: Per-provider health monitoring
- **CORS Enabled**: Ready for cross-origin requests
- **Well-Documented**: Auto-generated Swagger/OpenAPI docs

## What This Project Shows

This repository demonstrates:
- ✅ RESTful API design using FastAPI
- ✅ React frontend with modern CSS
- ✅ HTTP client communication with async/await
- ✅ Configuration management with environment variables
- ✅ Error handling and validation with Pydantic
- ✅ Clean project structure
- ✅ Docker-ready development setup
- ✅ GitHub Actions for CI/CD (planned)
- ✅ Professional README documentation

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Pydantic** - Data validation
- **HTTPX** - Async HTTP client
- **Uvicorn** - ASGI server

### Frontend
- **React** - UI library
- **React DOM** - Rendering engine
- **Vanilla CSS** - Styling

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- pip and npm

### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env

# Add your API keys to .env
# OPENAI_API_KEY=your-key-here
# ANTHROPIC_API_KEY=your-key-here
# ADMIN_API_KEY=your-admin-key-here

# Run the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
```

The frontend will be available at: http://localhost:3000

## API Endpoints

### Health Check
```
GET /health
```

### List Providers
```
GET /providers
```

### Send Chat Message
```
POST /chat
Content-Type: application/json

{
  "provider": "openai",
  "model": "gpt-3.5-turbo",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ],
  "temperature": 0.7,
  "max_tokens": 1000
}
```

### Provider Health Check
```
GET /health-check/{provider}
```

### Usage Stats (Admin)
```
GET /stats
X-API-Key: your-admin-key-here
```

## Project Structure

```
free-llm-gateway/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   └── .env.example         # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── App.js           # Main React component
│   │   ├── App.css          # Component styles
│   │   ├── index.js         # Entry point
│   │   └── index.css        # Global styles
│   ├── index.html           # HTML template
│   └── package.json         # Node dependencies
├── tests/
│   ├── unit/                # Unit tests
│   └── integration/         # Integration tests
├── scripts/
│   └── deploy.sh            # Deployment script
├── docs/                    # Additional documentation
├── .github/
│   └── workflows/           # GitHub Actions
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Multi-container setup
├── README.md                # This file
└── vercel.json              # Vercel configuration
```

## Deployment

### Vercel (Frontend)

```bash
cd frontend
vercel
```

Update `REACT_APP_API_URL` in `.env.local` to point to your backend.

### Docker

```bash
# Build and run
docker-compose up -d

# Or manually
docker build -t free-llm-gateway .
docker run -p 8000:8000 -p 3000:3000 --env-file .env free-llm-gateway
```

## Contributing

Contributions welcome! This project is meant to showcase engineering skills in an open source context.

## License

MIT License - feel free to use this code for your own learning and projects.

---

Generated with [Claude Code](https://claude.com/claude-code)
