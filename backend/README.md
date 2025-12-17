# Selection-Aware RAG Backend

FastAPI backend for the Physical AI & Humanoid Robotics book chatbot.

**Powered by Google Gemini API** for embeddings and chat completions.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

3. Run the server:
```bash
uvicorn main:app --reload
```

Server runs at `http://localhost:8000`

## API Endpoints

- `POST /embed` - Index book content from /docs directory
- `POST /query` - Answer questions using RAG
- `POST /highlight` - Store user text highlights
- `GET /health` - Health check

## First-Time Setup

After starting the server, index the book content:

```bash
curl -X POST http://localhost:8000/embed
```

This processes the 4 module files and stores embeddings in Qdrant.

## API Documentation

Interactive API docs available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
