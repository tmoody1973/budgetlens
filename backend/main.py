"""
Budget Explorer FastAPI Server

Exposes Google ADK agents via AG-UI protocol for CopilotKit integration.
"""

import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from ag_ui_adk import ADKAgent, add_adk_fastapi_endpoint
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Budget Explorer API",
    description="AI-powered budget analysis backend with AG-UI protocol",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js dev server
        "http://127.0.0.1:3000",
        "https://*.vercel.app",   # Vercel deployment
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and create the chat orchestrator agent
from agents import root_agent

# Create ADK middleware wrapper for the orchestrator agent
adk_agent = ADKAgent(
    adk_agent=root_agent,
    app_name="budget_explorer",
    user_id="demo_user",
    session_timeout_seconds=3600,
    use_in_memory_services=True
)

# Add the AG-UI protocol endpoint at root path
add_adk_fastapi_endpoint(app, adk_agent, path="/")

# Add direct document processing endpoint (bypasses AG-UI protocol)
from process_document_direct import router as process_router
app.include_router(process_router)

# Add document deletion endpoint
from delete_document import router as delete_router
app.include_router(delete_router)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint to verify server status."""
    return JSONResponse(
        content={
            "status": "healthy",
            "service": "Budget Explorer API",
            "version": "1.0.0",
            "environment": os.getenv("ENVIRONMENT", "development")
        }
    )

# Agent status endpoint
@app.get("/agent/status")
async def agent_status():
    """Check agent configuration and availability."""
    try:
        # Get sub-agent info
        sub_agents = []
        if hasattr(root_agent, 'sub_agents') and root_agent.sub_agents:
            for agent in root_agent.sub_agents:
                sub_agents.append({
                    "name": agent.name if hasattr(agent, 'name') else "unknown",
                    "model": agent.model if hasattr(agent, 'model') else "unknown"
                })

        return JSONResponse(
            content={
                "status": "ready",
                "orchestrator": {
                    "name": root_agent.name if hasattr(root_agent, 'name') else "unknown",
                    "model": root_agent.model if hasattr(root_agent, 'model') else "unknown",
                    "sub_agents_count": len(sub_agents)
                },
                "sub_agents": sub_agents
            }
        )
    except Exception as e:
        logger.error(f"Error checking agent status: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "error": f"Error initializing agents: {str(e)}",
                "status_code": 500
            }
        )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Log server startup information."""
    logger.info("=" * 60)
    logger.info("Budget Explorer API Server")
    logger.info("=" * 60)
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
    logger.info(f"Port: {os.getenv('PORT', '8000')}")
    logger.info(f"Host: {os.getenv('HOST', '0.0.0.0')}")
    logger.info("")
    logger.info("Available endpoints:")
    logger.info("  - GET  /health              - Health check")
    logger.info("  - GET  /agent/status        - Agent status")
    logger.info("  - POST /                    - AG-UI protocol endpoint")
    logger.info("")
    logger.info("Google ADK AG-UI server is ready for CopilotKit integration")
    logger.info("=" * 60)

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    logger.info("Shutting down Budget Explorer API Server...")

if __name__ == "__main__":
    import uvicorn

    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    environment = os.getenv("ENVIRONMENT", "development")

    # Run server
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=(environment == "development"),
        log_level="info"
    )
