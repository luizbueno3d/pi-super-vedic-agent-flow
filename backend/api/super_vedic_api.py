"""Super Vedic Astrology API - Backend with 5-Call Pipeline"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, List
import sys
import os
import asyncio
import webbrowser

# Add the engine to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.engine.ephemeris import calculate_chart, ChartData
from backend.agents import AgentOrchestrator

# Import ChatGPT OAuth
try:
    from backend.auth.chatgpt_oauth import chatgpt_client, AVAILABLE_MODELS
    from backend.auth.callback_server import oauth_server
    CHATGPT_AUTH_AVAILABLE = True
except ImportError:
    CHATGPT_AUTH_AVAILABLE = False
    chatgpt_client = None
    AVAILABLE_MODELS = {}
    oauth_server = None

app = FastAPI(
    title="Super Vedic Astrology API",
    description="AI-powered Vedic astrology readings with 5-call pipeline",
    version="2.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081", "http://localhost:19006", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent orchestrator
orchestrator = AgentOrchestrator()

# Start OAuth callback server if available
if CHATGPT_AUTH_AVAILABLE and oauth_server:
    @app.on_event("startup")
    async def startup_event():
        # Load existing Codex CLI auth automatically if present
        if chatgpt_client:
            try:
                chatgpt_client.load_codex_cli_auth()
            except Exception as e:
                print(f"[STARTUP] Failed to load Codex CLI auth: {e}")

        # Start callback server, but don't crash app if port is already in use
        try:
            oauth_server.start()
        except OSError as e:
            print(f"[STARTUP] OAuth callback server not started: {e}")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        oauth_server.stop()


class OAuthCallbackResponse(BaseModel):
    success: bool
    message: str
    authenticated: bool = False


class ModelListResponse(BaseModel):
    models: list
    authenticated: bool
    active_provider: str = ""


class BirthDataRequest(BaseModel):
    name: str = ""
    date: str  # YYYY-MM-DD
    time: str  # HH:MM
    location: str = ""
    latitude: float
    longitude: float
    tz_offset: float = -3.0


class FollowUpRequest(BaseModel):
    question: str


@app.get("/")
async def root():
    return {
        "name": "Super Vedic Astrology API",
        "version": "2.0.0",
        "pipeline": "5-call (Researcher → Critic → Gatekeeper → Verifier → Generator)",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/api/auth/chatgpt", response_class=HTMLResponse)
async def chatgpt_auth_start():
    """Start ChatGPT OAuth authentication flow."""
    if not CHATGPT_AUTH_AVAILABLE or not chatgpt_client:
        raise HTTPException(status_code=503, detail="ChatGPT OAuth not available")
    
    try:
        auth_url = await chatgpt_client.start_auth_flow()
        
        if auth_url == "codex-cli-auth-loaded":
            return HTMLResponse(content="""
            <!DOCTYPE html>
            <html>
            <head><title>ChatGPT Authentication</title></head>
            <body style="font-family: sans-serif; text-align: center; padding: 50px;">
                <h1>ChatGPT Authentication Active</h1>
                <p>Loaded your existing Codex CLI ChatGPT OAuth session.</p>
                <p>The app will use ChatGPT OAuth first and fall back to MiMo only if the call fails.</p>
                <p><a href="/api/auth/status">Check auth status</a> · <a href="/api/models">View models</a></p>
            </body>
            </html>
            """)
        
        # Return HTML page with redirect
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>ChatGPT Authentication</title>
            <style>
                body {{ font-family: sans-serif; text-align: center; padding: 50px; }}
                .btn {{ 
                    display: inline-block; 
                    padding: 15px 30px; 
                    background: #10a37f; 
                    color: white; 
                    text-decoration: none; 
                    border-radius: 8px;
                    font-size: 18px;
                    margin-top: 20px;
                }}
                .btn:hover {{ background: #0d8c6d; }}
            </style>
        </head>
        <body>
            <h1>Authenticate with ChatGPT</h1>
            <p>Click the button below to authenticate with your ChatGPT Plus/Pro subscription.</p>
            <p>This will give you access to GPT-5.x models for your readings.</p>
            <a href="{auth_url}" class="btn">Authenticate with ChatGPT</a>
            <p style="margin-top: 30px; color: #666;">
                You'll be redirected to OpenAI's login page, then back here.
            </p>
        </body>
        </html>
        """
        return HTMLResponse(content=html_content)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start auth flow: {e}")


@app.get("/api/auth/chatgpt/callback")
async def chatgpt_auth_callback(code: str = None, state: str = None, error: str = None):
    """Handle ChatGPT OAuth callback."""
    if not CHATGPT_AUTH_AVAILABLE or not chatgpt_client:
        raise HTTPException(status_code=503, detail="ChatGPT OAuth not available")
    
    if error:
        return OAuthCallbackResponse(
            success=False,
            message=f"Authentication failed: {error}",
            authenticated=False
        )
    
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")
    
    try:
        success = await chatgpt_client.complete_auth_flow(code, state or "")
        
        if success:
            return OAuthCallbackResponse(
                success=True,
                message="Authentication successful! You can now use GPT-5.x models.",
                authenticated=True
            )
        else:
            return OAuthCallbackResponse(
                success=False,
                message="Authentication failed - invalid code or state",
                authenticated=False
            )
    
    except Exception as e:
        return OAuthCallbackResponse(
            success=False,
            message=f"Authentication error: {e}",
            authenticated=False
        )


@app.get("/api/auth/status")
async def auth_status():
    """Get current authentication status."""
    if not CHATGPT_AUTH_AVAILABLE or not chatgpt_client:
        return {
            "authenticated": False,
            "provider": "mimo",
            "message": "ChatGPT OAuth not available"
        }
    
    return {
        "authenticated": chatgpt_client.state.is_authenticated,
        "provider": "chatgpt" if chatgpt_client.state.is_authenticated else "mimo",
        "message": "Connected to ChatGPT" if chatgpt_client.state.is_authenticated else "Using MiMo"
    }


@app.get("/api/models", response_model=ModelListResponse)
async def list_models():
    """List available models."""
    authenticated = False
    active_provider = "mimo"
    
    if CHATGPT_AUTH_AVAILABLE and chatgpt_client:
        authenticated = chatgpt_client.state.is_authenticated
        if authenticated:
            active_provider = "chatgpt"
    
    models = [
        {"id": "mimo-v2.5", "name": "MiMo 2.5", "provider": "mimo"},
        {"id": "nvidia/nemotron-3-super-120b-a12b:free", "name": "Nemotron 3 Super", "provider": "openrouter"},
        {"id": "google/gemma-4-31b-it:free", "name": "Gemma 4", "provider": "openrouter"},
    ]
    
    if authenticated:
        # Add ChatGPT models
        for model_id, model_info in AVAILABLE_MODELS.items():
            models.insert(0, {
                "id": model_id,
                "name": model_info["name"],
                "provider": "chatgpt"
            })
    
    return ModelListResponse(
        models=models,
        authenticated=authenticated,
        active_provider=active_provider
    )


@app.post("/api/chart")
async def generate_chart(request: BirthDataRequest):
    """Generate a Vedic chart from birth data."""
    try:
        year, month, day = map(int, request.date.split('-'))
        hour, minute = map(int, request.time.split(':'))
        
        chart = calculate_chart(
            year=year, month=month, day=day,
            hour=hour, minute=minute,
            lat=request.latitude, lon=request.longitude,
            name=request.name, place=request.location,
            tz_offset=request.tz_offset
        )
        
        return {
            "name": chart.name,
            "birth_date": chart.birth_date,
            "birth_time": chart.birth_time,
            "birth_place": chart.birth_place,
            "latitude": chart.latitude,
            "longitude": chart.longitude,
            "ayanamsa": chart.ayanamsa,
            "ascendant": {
                "name": chart.ascendant.name,
                "rashi": chart.ascendant.rashi,
                "degree_in_sign": chart.ascendant.degree_in_sign,
                "nakshatra": chart.ascendant.nakshatra,
                "pada": chart.ascendant.pada,
                "house": chart.ascendant.house,
                "retrograde": chart.ascendant.retrograde
            } if chart.ascendant else {},
            "planets": {
                name: {
                    "name": planet.name,
                    "longitude": planet.longitude,
                    "rashi": planet.rashi,
                    "nakshatra": planet.nakshatra,
                    "pada": planet.pada,
                    "house": planet.house,
                    "retrograde": planet.retrograde,
                    "degree_in_sign": planet.degree_in_sign
                }
                for name, planet in chart.planets.items()
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/reading")
async def generate_reading(request: BirthDataRequest):
    """Generate a full AI-powered reading with 5-call pipeline."""
    try:
        # Generate chart
        year, month, day = map(int, request.date.split('-'))
        hour, minute = map(int, request.time.split(':'))
        
        chart = calculate_chart(
            year=year, month=month, day=day,
            hour=hour, minute=minute,
            lat=request.latitude, lon=request.longitude,
            name=request.name, place=request.location,
            tz_offset=request.tz_offset
        )
        
        # Convert chart to dict for agents
        chart_dict = {
            "name": chart.name,
            "birth_date": chart.birth_date,
            "birth_time": chart.birth_time,
            "birth_place": chart.birth_place,
            "latitude": chart.latitude,
            "longitude": chart.longitude,
            "ayanamsa": chart.ayanamsa,
            "ascendant": {
                "rashi": chart.ascendant.rashi,
                "degree_in_sign": chart.ascendant.degree_in_sign,
                "nakshatra": chart.ascendant.nakshatra,
                "pada": chart.ascendant.pada,
                "house": chart.ascendant.house,
                "retrograde": chart.ascendant.retrograde
            } if chart.ascendant else {},
            "planets": {
                name: {
                    "name": planet.name,
                    "rashi": planet.rashi,
                    "degree_in_sign": planet.degree_in_sign,
                    "nakshatra": planet.nakshatra,
                    "pada": planet.pada,
                    "house": planet.house,
                    "retrograde": planet.retrograde,
                    "combust": getattr(planet, 'combust', False),
                    "vargottama": getattr(planet, 'vargottama', False),
                    "exaltation_status": getattr(planet, 'exaltation_status', 'N/A')
                }
                for name, planet in chart.planets.items()
            },
            "house_cusps_whole": chart.house_cusps_whole,
            "house_cusps_placidus": chart.house_cusps_placidus
        }
        
        # Run 5-call pipeline
        result = await orchestrator.run_full_reading(chart_dict)
        
        return {
            "id": result["session_id"],
            "chart": chart_dict,
            "reading": result["final_reading"],
            "pipeline_steps": result["pipeline_steps"],
            "total_tokens": result["total_tokens"],
            "status": result["status"],
            "elapsed_seconds": result["elapsed_seconds"],
            "created_at": result["created_at"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/reading/{session_id}/followup")
async def follow_up_question(session_id: str, request: FollowUpRequest):
    """Ask a follow-up question about a reading."""
    try:
        result = await orchestrator.ask_followup(session_id, request.question)
        
        return {
            "session_id": session_id,
            "question": result["question"],
            "answer": result["answer"],
            "tokens_used": result["tokens_used"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
