#!/usr/bin/env python3
"""
Simple On-Demand FastAPI Server for L-Mobile Chatbot
Uses on-demand page loading to avoid memory issues
"""

import os
import sys
from typing import List, Dict, Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="L-Mobile Chatbot API - On-Demand",
    description="Simple API for PDF-based chatbot using on-demand page loading + disk-persistent RAG",
    version="4.0.0"
)

# Serve extracted images as static files for the extension/UI
# Ensure images directory exists to avoid startup errors
IMAGES_DIR = os.getenv("IMAGES_DIR", "images")
os.makedirs(IMAGES_DIR, exist_ok=True)
app.mount("/images", StaticFiles(directory=IMAGES_DIR), name="images")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Global chatbot instance
chatbot = None

@app.on_event("startup")
async def startup_event():
    """Initialize chatbot on startup"""
    global chatbot
    
    try:
        logger.info("Initializing Simple On-Demand L-Mobile Chatbot API v4.0 (RAG)...")
        
        # Import and initialize on-demand chatbot
        from simple_on_demand_chatbot import SimpleOnDemandChatbot
        chatbot = SimpleOnDemandChatbot()
        
        # Load PDF info (doesn't load all content)
        success = chatbot.load_pdf_info()
        if success:
            logger.info("✅ PDF info loaded successfully")
        else:
            logger.error("❌ Failed to load PDF info")
        
        logger.info("✅ API initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Error during startup: {str(e)}")
        raise

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "status": "running",
            "message": "L-Mobile Chatbot API v4.0 (On-Demand + RAG) is running",
            "version": "4.0.0",
            "features": ["on_demand_loading", "disk_persistent_rag", "minimal_memory", "fast_responses"]
    }

@app.get("/status")
async def get_status():
    """Get API status and statistics"""
    try:
        if not chatbot:
            return {
                "status": "error",
                "message": "Chatbot not initialized",
                "stats": {}
            }
        
        status = chatbot.get_status()
        stats = {
            "chatbot_loaded": True,
            "pdf_loaded": status['pdf_loaded'],
            "total_pages": status['total_pages'],
            "cached_pages": status['cached_pages'],
            "version": "4.0.0"
        }
        
        return {
            "status": "healthy",
            "message": "API is running with on-demand chatbot + RAG",
            "stats": stats
        }
        
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: dict):
    """Chat endpoint for asking questions about PDFs"""
    try:
        logger.info(f"Received chat request: {request}")

        if not chatbot:
            logger.error("Chatbot not initialized")
            raise HTTPException(status_code=503, detail="Chatbot not initialized")

        # Extract query
        query = request.get("query", "")

        if not query:
            logger.error("No query provided")
            raise HTTPException(status_code=400, detail="Query is required")

        logger.info(f"Processing query: {query}")

        # Use RAG-enabled chatbot
        result = chatbot.chat(query)

        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/test")
async def test_chatbot():
    """Test endpoint to verify chatbot is working"""
    try:
        if not chatbot:
            return {"error": "Chatbot not initialized"}
        
        status = chatbot.get_status()
        # Test with a simple question (works even if pdf not preloaded; retrieval may return empty)
        test_result = chatbot.chat("What is L-Mobile?")
        
        return {
            "status": "working",
            "test_query": "What is L-Mobile?",
            "test_response": test_result['response'][:100] + "...",
            "sources_found": len(test_result.get('sources', [])),
            "images": test_result.get('images', [])
        }
        
    except Exception as e:
        return {"error": str(e)}

@app.post("/index")
async def index_pdf(request: dict):
    """Index a PDF into the disk-persistent vector store. Request: {"pdf_path": str, "doc_id": str}"""
    try:
        if not chatbot:
            raise HTTPException(status_code=503, detail="Chatbot not initialized")
        pdf_path = request.get("pdf_path")
        doc_id = request.get("doc_id")
        if not pdf_path or not doc_id:
            raise HTTPException(status_code=400, detail="pdf_path and doc_id are required")
        result = chatbot.index_pdf_to_vectorstore(pdf_path, doc_id)
        return {"status": "ok", **result}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Indexing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    global chatbot
    if chatbot:
        chatbot.close()
        logger.info("Chatbot closed")

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv('SERVER_HOST', 'localhost')
    port = int(os.getenv('SERVER_PORT', 8000))
    
    logger.info(f"Starting Simple On-Demand L-Mobile Chatbot API v4.0 on {host}:{port}")
    
    uvicorn.run(
        "simple_on_demand_server:app",
        host=host,
        port=port,
        reload=False,
        log_level="info"
    ) 