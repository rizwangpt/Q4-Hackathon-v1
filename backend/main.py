"""
Selection-Aware RAG Backend
FastAPI application for book content indexing and question answering
Uses Google Gemini API for embeddings and chat completions
"""

import os
import uuid
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

import google.generativeai as genai
from qdrant_client import QdrantClient
from qdrant_client.http import models
import psycopg2
from psycopg2.extras import RealDictCursor

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Selection-Aware RAG API",
    description="Backend for Physical AI & Humanoid Robotics book chatbot",
    version="2.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Docusaurus dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
NEON_DATABASE_URL = os.getenv("NEON_DATABASE_URL")

# Initialize Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Qdrant client
qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

# Constants
EMBEDDING_MODEL = "models/embedding-001"
CHAT_MODEL = "gemini-1.5-flash"
EMBEDDING_DIMENSION = 768  # Gemini embedding-001 produces 768-dimensional vectors
COLLECTION_BOOK = "book_content"
COLLECTION_HIGHLIGHTS = "user_highlights"
MAX_CHUNK_TOKENS = 2048
RETRIEVAL_TOP_K = 5

# Pydantic models
class EmbedRequest(BaseModel):
    """Request model for embedding book content"""
    pass

class EmbedResponse(BaseModel):
    """Response model for embedding operation"""
    status: str
    chunks_indexed: int
    modules: List[str]

class QueryRequest(BaseModel):
    """Request model for RAG query"""
    question: str = Field(..., min_length=1, max_length=500)
    session_id: str = Field(..., description="UUID v4 session identifier")

class SourceCitation(BaseModel):
    """Source citation for RAG response"""
    module: str
    section: str
    text: str

class QueryResponse(BaseModel):
    """Response model for RAG query"""
    answer: str
    sources: List[SourceCitation]
    tokens_used: Optional[int] = None

class HighlightRequest(BaseModel):
    """Request model for storing user highlight"""
    text: str = Field(..., min_length=1, max_length=5000)
    module: str = Field(..., description="Module name (e.g., module1-ros2)")
    session_id: str = Field(..., description="UUID v4 session identifier")

class HighlightResponse(BaseModel):
    """Response model for highlight storage"""
    highlight_id: int
    status: str


# Database helper functions
def get_db_connection():
    """Get PostgreSQL database connection"""
    try:
        conn = psycopg2.connect(NEON_DATABASE_URL)
        return conn
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Database unavailable: {str(e)}")

def init_database():
    """Initialize database tables if they don't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id UUID PRIMARY KEY,
            created_at TIMESTAMP DEFAULT NOW(),
            last_activity TIMESTAMP DEFAULT NOW()
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS highlights (
            id SERIAL PRIMARY KEY,
            session_id UUID REFERENCES sessions(session_id),
            module VARCHAR(100) NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_highlights_session ON highlights(session_id);
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id SERIAL PRIMARY KEY,
            session_id UUID REFERENCES sessions(session_id),
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            sources JSONB,
            created_at TIMESTAMP DEFAULT NOW()
        );
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_conversations_session ON conversations(session_id);
    """)

    conn.commit()
    cursor.close()
    conn.close()

def ensure_session_exists(session_id: str):
    """Ensure session exists in database"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sessions (session_id, created_at, last_activity)
        VALUES (%s, NOW(), NOW())
        ON CONFLICT (session_id) DO UPDATE
        SET last_activity = NOW();
    """, (session_id,))

    conn.commit()
    cursor.close()
    conn.close()


# Embedding helper functions
def generate_embedding(text: str) -> List[float]:
    """Generate embedding vector using Gemini API"""
    try:
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=text,
            task_type="retrieval_document"
        )
        return result['embedding']
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding generation failed: {str(e)}")

def generate_query_embedding(text: str) -> List[float]:
    """Generate embedding vector for queries using Gemini API"""
    try:
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=text,
            task_type="retrieval_query"
        )
        return result['embedding']
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query embedding generation failed: {str(e)}")

def chunk_text(text: str, max_tokens: int = 500) -> List[str]:
    """Split text into chunks (simple sentence-based splitting)"""
    sentences = text.split('. ')
    chunks = []
    current_chunk = []
    current_length = 0

    for sentence in sentences:
        sentence_length = len(sentence.split())

        if current_length + sentence_length > max_tokens and current_chunk:
            chunks.append('. '.join(current_chunk) + '.')
            current_chunk = [sentence]
            current_length = sentence_length
        else:
            current_chunk.append(sentence)
            current_length += sentence_length

    if current_chunk:
        chunks.append('. '.join(current_chunk))

    return chunks


# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Initialize database and Qdrant collections on startup"""
    init_database()

    # Create Qdrant collections if they don't exist
    try:
        qdrant_client.create_collection(
            collection_name=COLLECTION_BOOK,
            vectors_config=models.VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=models.Distance.COSINE
            )
        )
    except Exception:
        pass  # Collection already exists

    try:
        qdrant_client.create_collection(
            collection_name=COLLECTION_HIGHLIGHTS,
            vectors_config=models.VectorParams(
                size=EMBEDDING_DIMENSION,
                distance=models.Distance.COSINE
            )
        )
    except Exception:
        pass  # Collection already exists

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Selection-Aware RAG API (Gemini-powered)",
        "version": "2.0.0",
        "embedding_model": EMBEDDING_MODEL,
        "chat_model": CHAT_MODEL
    }

@app.post("/embed", response_model=EmbedResponse)
async def embed_book_content():
    """
    Index book content from /docs directory
    Generates embeddings using Gemini and stores in Qdrant
    """
    docs_dir = "../docs"
    modules = ["module1-ros2.md", "module2-digital-twin.md", "module3-nvidia-isaac.md", "module4-vla.md"]

    total_chunks = 0
    indexed_modules = []

    for module_file in modules:
        file_path = os.path.join(docs_dir, module_file)

        if not os.path.exists(file_path):
            continue

        # Read module content
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Extract module name (without .md extension)
        module_name = module_file.replace('.md', '')

        # Split into chunks
        chunks = chunk_text(content)

        # Generate embeddings and store in Qdrant
        for idx, chunk in enumerate(chunks):
            embedding = generate_embedding(chunk)

            point_id = f"{module_name}_{idx}"

            qdrant_client.upsert(
                collection_name=COLLECTION_BOOK,
                points=[
                    models.PointStruct(
                        id=hash(point_id) % (2**63),  # Convert string to int ID
                        vector=embedding,
                        payload={
                            "module": module_name,
                            "chunk_index": idx,
                            "text": chunk,
                            "type": "book_content"
                        }
                    )
                ]
            )

            total_chunks += 1

        indexed_modules.append(module_name)

    return EmbedResponse(
        status="success",
        chunks_indexed=total_chunks,
        modules=indexed_modules
    )

@app.post("/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """
    Answer user question using RAG with Gemini
    Retrieves relevant content from book and user highlights, generates answer
    """
    # Ensure session exists
    ensure_session_exists(request.session_id)

    # Generate embedding for question using query task type
    question_embedding = generate_query_embedding(request.question)

    # Search book content
    book_results = qdrant_client.search(
        collection_name=COLLECTION_BOOK,
        query_vector=question_embedding,
        limit=RETRIEVAL_TOP_K,
        with_payload=True
    )

    # Search user highlights
    try:
        highlight_results = qdrant_client.search(
            collection_name=COLLECTION_HIGHLIGHTS,
            query_vector=question_embedding,
            limit=3,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="session_id",
                        match=models.MatchValue(value=request.session_id)
                    )
                ]
            ),
            with_payload=True
        )
    except Exception:
        highlight_results = []

    # Build context from retrieved passages
    context_parts = []
    sources = []

    # Add book content with module numbers
    module_map = {
        "module1-ros2": "Module 1",
        "module2-digital-twin": "Module 2",
        "module3-nvidia-isaac": "Module 3",
        "module4-vla": "Module 4"
    }

    for result in book_results:
        payload = result.payload
        module_display = module_map.get(payload['module'], payload['module'])
        context_parts.append(f"[{module_display}] {payload['text']}")
        sources.append(SourceCitation(
            module=module_display,
            section=payload.get('section', 'N/A'),
            text=payload['text'][:200] + "..."  # Truncate for response
        ))

    # Add user highlights
    if highlight_results:
        context_parts.append("\n--- User's Highlighted Sections ---")
        for result in highlight_results:
            payload = result.payload
            module_display = module_map.get(payload['module'], payload['module'])
            context_parts.append(f"[Highlighted from {module_display}] {payload['text']}")

    context = "\n\n".join(context_parts)

    # Generate answer using Gemini
    system_instruction = """You are a helpful assistant for a Physical AI & Humanoid Robotics course.
Answer questions based ONLY on the provided context from the book content.
If the answer is not in the context, say "I don't have information about that in the book content."
Always cite the specific Module number (Module 1-4) when referencing information.
Keep answers concise and technical."""

    try:
        model = genai.GenerativeModel(
            model_name=CHAT_MODEL,
            system_instruction=system_instruction
        )

        prompt = f"""Context from the book:
{context}

Question: {request.question}

Provide a concise technical answer citing the specific Module (1-4)."""

        response = model.generate_content(prompt)
        answer = response.text

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answer generation failed: {str(e)}")

    # Store conversation in database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO conversations (session_id, question, answer, sources)
        VALUES (%s, %s, %s, %s);
    """, (request.session_id, request.question, answer, None))  # JSONB sources omitted for simplicity
    conn.commit()
    cursor.close()
    conn.close()

    return QueryResponse(
        answer=answer,
        sources=sources[:3],  # Limit sources in response
        tokens_used=None  # Gemini doesn't provide token count in the same way
    )

@app.post("/highlight", response_model=HighlightResponse)
async def store_highlight(request: HighlightRequest):
    """
    Store user text highlight
    Saves to Neon Postgres and generates Gemini embedding for Qdrant
    """
    # Validate text length
    if len(request.text.split()) > 1000:
        raise HTTPException(status_code=400, detail="Highlighted text exceeds 1000 words")

    # Ensure session exists
    ensure_session_exists(request.session_id)

    # Store in database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO highlights (session_id, module, text)
        VALUES (%s, %s, %s)
        RETURNING id;
    """, (request.session_id, request.module, request.text))
    highlight_id = cursor.fetchone()[0]
    conn.commit()
    cursor.close()
    conn.close()

    # Generate embedding and store in Qdrant
    try:
        embedding = generate_embedding(request.text)

        qdrant_client.upsert(
            collection_name=COLLECTION_HIGHLIGHTS,
            points=[
                models.PointStruct(
                    id=highlight_id,
                    vector=embedding,
                    payload={
                        "session_id": request.session_id,
                        "module": request.module,
                        "text": request.text,
                        "type": "user_highlight"
                    }
                )
            ]
        )
    except Exception as e:
        # Log error but don't fail the request (highlight is saved in DB)
        print(f"Warning: Failed to embed highlight: {str(e)}")

    return HighlightResponse(
        highlight_id=highlight_id,
        status="stored"
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "models": {
            "embedding": EMBEDDING_MODEL,
            "chat": CHAT_MODEL
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
