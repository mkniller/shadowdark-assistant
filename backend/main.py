"""
FastAPI backend for Shadowdark RAG Assistant
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import logging

from config import settings
from rag.query_engine import QueryEngine
from llm.lm_studio import LMStudioClient

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Shadowdark RAG Backend",
    description="Local RAG service for Shadowdark RPG",
    version="1.0.0"
)

# Enable CORS for Foundry VTT
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
query_engine = None
llm_client = None


@app.on_event("startup")
async def startup_event():
    """Initialize RAG components on startup"""
    global query_engine, llm_client
    logger.info("Initializing Shadowdark RAG Backend...")

    # Initialize query engine (loads ChromaDB and embeddings)
    query_engine = QueryEngine()

    # Initialize LM Studio client
    llm_client = LMStudioClient()

    logger.info("Backend ready!")


class QueryRequest(BaseModel):
    """Request model for query endpoint"""
    query: str
    top_k: Optional[int] = None


class QueryResponse(BaseModel):
    """Response model for query endpoint"""
    response: str
    sources: list[dict]
    query: str


@app.post("/query", response_model=QueryResponse)
async def handle_query(request: QueryRequest):
    """
    Handle a query from Foundry VTT

    Args:
        request: QueryRequest with user's question

    Returns:
        QueryResponse with answer and sources
    """
    try:
        # Retrieve relevant documents
        top_k = request.top_k or settings.TOP_K_RESULTS
        retrieved_docs = query_engine.retrieve(request.query, top_k=top_k)

        if not retrieved_docs:
            return QueryResponse(
                response="I couldn't find any relevant information in the rulebooks for that question.",
                sources=[],
                query=request.query
            )

        # Build context from retrieved documents
        context = "\n\n".join([
            f"[Source: {doc['metadata']['source']}, Page {doc['metadata']['page']}]\n{doc['text']}"
            for doc in retrieved_docs
        ])

        # Construct prompt for LLM
        prompt = build_prompt(request.query, context)

        # Generate response using LM Studio
        llm_response = await llm_client.generate(prompt)

        # Format sources
        sources = [
            {
                "document": doc['metadata']['source'],
                "page": doc['metadata']['page'],
                "relevance": round(1 - doc['distance'], 3)  # Convert distance to similarity score
            }
            for doc in retrieved_docs
        ]

        return QueryResponse(
            response=llm_response,
            sources=sources,
            query=request.query
        )

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def build_prompt(query: str, context: str) -> str:
    """
    Build the prompt for LM Studio

    Args:
        query: User's question
        context: Retrieved context from rulebooks

    Returns:
        Formatted prompt string
    """
    return f"""You are a helpful assistant for the Shadowdark tabletop RPG. Answer the user's question based on the provided context from the official rulebooks.

Context from rulebooks:
{context}

User question: {query}

Instructions:
- Answer based primarily on the provided context
- Be concise and specific
- If the context doesn't contain enough information, say so
- Reference specific rules or page numbers when applicable
- Use game terminology accurately

Answer:"""


@app.get("/health")
async def health_check():
    """
    Health check endpoint

    Returns:
        Status of backend and LM Studio connection
    """
    lm_studio_status = await llm_client.check_connection()
    return {
        "status": "healthy",
        "vector_db": "connected",
        "vector_db_docs": query_engine.vector_store.count(),
        "lm_studio": "connected" if lm_studio_status else "disconnected"
    }


@app.get("/stats")
async def get_stats():
    """
    Get statistics about the RAG system

    Returns:
        Dict with configuration and document stats
    """
    stats = query_engine.get_stats()
    return stats


if __name__ == "__main__":
    import uvicorn

    # Prepare SSL configuration if enabled
    ssl_config = {}
    if settings.USE_SSL:
        ssl_config["ssl_keyfile"] = settings.SSL_KEYFILE
        ssl_config["ssl_certfile"] = settings.SSL_CERTFILE
        logger.info(f"Starting server with HTTPS on {settings.BACKEND_HOST}:{settings.BACKEND_PORT}")
    else:
        logger.info(f"Starting server with HTTP on {settings.BACKEND_HOST}:{settings.BACKEND_PORT}")

    uvicorn.run(
        app,
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        log_level="info",
        **ssl_config
    )
