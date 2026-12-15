"""
FreeLLM Gateway
A unified API gateway for multiple LLM providers.
Built with FastAPI - Open Source contribution showcase.
"""

from fastapi import FastAPI, HTTPException, Request, security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
import os
import httpx
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="FreeLLM Gateway",
    description="Unified API gateway for multiple LLM providers - OSS Open Source contribution",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Provider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    HUGGINGFACE = "huggingface"
    LOCAL = "local"

class Message(BaseModel):
    role: str = Field(..., description="Message role: 'user', 'assistant', or 'system'")
    content: str = Field(..., description="Message content")

class ChatRequest(BaseModel):
    provider: Provider = Field(..., description="LLM provider to use")
    messages: List[Message] = Field(..., description="Conversation messages")
    model: Optional[str] = Field(None, description="Custom model name, defaults to provider default")
    temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: Optional[int] = Field(2048, ge=1, description="Maximum tokens to generate")

class ChatResponse(BaseModel):
    model: str
    provider: str
    content: str
    usage: Dict[str, int]
    timestamp: str
    latency_ms: float

class HealthResponse(BaseModel):
    status: str
    version: str
    providers: List[str]
    timestamp: str

# In-memory usage tracking (replace with Redis for production)
usage_tracker = {}
provider_configs = {
    Provider.OPENAI: {
        "base_url": "https://api.openai.com/v1",
        "models": ["gpt-4", "gpt-3.5-turbo"],
        "default_model": "gpt-3.5-turbo"
    },
    Provider.ANTHROPIC: {
        "base_url": "https://api.anthropic.com/v1",
        "models": ["claude-3-opus-20240229", "claude-3-sonnet-20240229", "claude-3-haiku-20240307"],
        "default_model": "claude-3-haiku-20240307"
    },
    Provider.HUGGINGFACE: {
        "base_url": "https://api-inference.huggingface.co/models",
        "models": ["meta-llama/Llama-2-7b-chat-hf", "mistralai/Mistral-7B-Instruct-v0.2", "HuggingFaceH4/zephyr-7b-beta"],
        "default_model": "meta-llama/Llama-2-7b-chat-hf"
    },
    Provider.LOCAL: {
        "base_url": "http://localhost:8000",
        "models": ["local-model"],
        "default_model": "local-model"
    }
}

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint for load balancers"""
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        providers=[p.value for p in Provider],
        timestamp=datetime.utcnow().isoformat()
    )

@app.get("/providers")
async def list_providers():
    """List available providers and their models"""
    return {
        "providers": [
            {
                "id": p.value,
                "name": p.name,
                "base_url": config["base_url"],
                "models": config["models"],
                "default_model": config["default_model"]
            }
            for p, config in provider_configs.items()
        ]
    }

@app.get("/stats")
async def get_stats(request: Request):
    """Get usage statistics (authenticated admin endpoint)"""
    api_key = request.headers.get("X-API-Key")
    expected_key = os.getenv("ADMIN_API_KEY", "dev-key-123")

    if api_key != expected_key:
        raise HTTPException(status_code=403, detail="Unauthorized")

    return {
        "usage": usage_tracker,
        "summary": {
            "total_requests": sum(v.get("count", 0) for v in usage_tracker.values()),
            "total_tokens": sum(v.get("tokens", 0) for v in usage_tracker.values()),
            "providers": {k: v["count"] for k, v in usage_tracker.items()}
        }
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a chat request to the specified LLM provider"""
    start_time = datetime.now()
    provider = request.provider
    config = provider_configs[provider]

    model = request.model or config["default_model"]

    try:
        # Build the API request
        api_messages = [{"role": m.role, "content": m.content} for m in request.messages]

        # Map messages for different providers
        if provider == Provider.OPENAI:
            api_url = f"{config['base_url']}/chat/completions"
            api_messages = [{"role": m.role, "content": m.content} for m in request.messages]
        elif provider == Provider.ANTHROPIC:
            api_url = f"{config['base_url']}/messages"
            api_messages = [{"role": m.role, "content": m.content} for m in request.messages]
        elif provider == Provider.HUGGINGFACE:
            model_full_path = f"{model}"
            api_url = f"{config['base_url']}/{model_full_path}"
        else:
            api_url = f"{config['base_url']}/chat"

        # Make the API call
        async with httpx.AsyncClient(timeout=60.0) as http_client:
            if provider in (Provider.OPENAI, Provider.ANTHROPIC):
                headers = {"content-type": "application/json"}
                # Add API key from environment
                if provider == Provider.OPENAI and os.getenv("OPENAI_API_KEY"):
                    headers["Authorization"] = f"Bearer {os.getenv('OPENAI_API_KEY')}"
                if provider == Provider.ANTHROPIC and os.getenv('ANTHROPIC_API_KEY'):
                    headers["x-api-key"] = os.getenv('ANTHROPIC_API_KEY')
                    headers["anthropic-version"] = "2023-06-01"

                response = await http_client.post(
                    api_url,
                    json={
                        "model": model,
                        "messages": api_messages,
                        "temperature": request.temperature,
                        "max_tokens": request.max_tokens
                    },
                    headers=headers
                )
            else:
                response = await http_client.post(
                    api_url,
                    json={"messages": api_messages},
                    headers={"content-type": "application/json"}
                )

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Provider error: {response.text}"
            )

        # Parse response
        if provider == Provider.OPENAI:
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            usage = result.get("usage", {})
        elif provider == Provider.ANTHROPIC:
            result = response.json()
            content = result["content"][0]["text"]
            usage = result.get("usage", {})
        else:
            result = response.json()
            content = result.get("generated_text", "")
            usage = {}

        # Track usage
        provider_key = provider.value
        if provider_key not in usage_tracker:
            usage_tracker[provider_key] = {"count": 0, "tokens": 0}
        usage_tracker[provider_key]["count"] += 1
        usage_tracker[provider_key]["tokens"] += usage.get("total_tokens", 0)

        latency = (datetime.now() - start_time).total_seconds() * 1000

        return ChatResponse(
            model=model,
            provider=provider_key,
            content=content,
            usage=usage,
            timestamp=datetime.utcnow().isoformat(),
            latency_ms=latency
        )

    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Provider request timed out")
    except Exception as e:
        logger.error(f"Error processing request: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/health-check/{provider}")
async def check_provider_health(provider: Provider):
    """Single provider health check"""
    config = provider_configs[provider]

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            if provider in (Provider.OPENAI, Provider.ANTHROPIC):
                url = f"{config['base_url']}/health"
            else:
                url = f"{config['base_url']}/"

            response = await client.get(url)
            return {"provider": provider.value, "status": "healthy" if response.status_code < 400 else "unhealthy"}
    except Exception as e:
        return {"provider": provider.value, "status": "unhealthy", "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
