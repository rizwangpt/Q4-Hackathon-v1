# Getting Started: Selection-Aware RAG System

Quick start guide for the Physical AI & Humanoid Robotics book chatbot.

## Project Structure

```
hackathon1-q4/
├── docs/                    # Book content (4 modules)
│   ├── module1-ros2.md
│   ├── module2-digital-twin.md
│   ├── module3-nvidia-isaac.md
│   └── module4-vla.md
├── backend/                 # FastAPI backend
│   ├── main.py             # API endpoints
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── src/theme/
│   └── Root.js             # Text selection hook
└── specs/001-selection-aware-rag/
    ├── spec.md             # Feature requirements
    └── plan.md             # Architecture design
```

## Setup Steps

### 1. Backend Setup

```bash
# Navigate to backend
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys:
# - OPENAI_API_KEY
# - QDRANT_URL
# - QDRANT_API_KEY
# - NEON_DATABASE_URL

# Run the server
uvicorn main:app --reload
```

Backend runs at `http://localhost:8000`

### 2. Frontend Setup

```bash
# Navigate to project root
cd ..

# Install Node dependencies
npm install

# Run Docusaurus
npm start
```

Frontend runs at `http://localhost:3000`

### 3. Index Book Content

After both servers are running:

```bash
curl -X POST http://localhost:8000/embed
```

This processes the 4 module files and creates embeddings in Qdrant.

## Features

### 1. Ask Questions

- Navigate to any module page
- Use the chatbot interface (to be integrated)
- Questions are answered using RAG from book content

### 2. Highlight Text

- Select text on any module page
- Click the "✨ Highlight" button that appears
- Or use keyboard shortcut: `Ctrl+H` (Windows/Linux) or `Cmd+H` (Mac)
- Highlights are stored and influence future answers

### 3. Conversation Context

- Ask follow-up questions without repeating context
- System maintains last 5 turns of conversation

## API Endpoints

- `POST /embed` - Index book content (run once)
- `POST /query` - Answer questions via RAG
- `POST /highlight` - Store text selections
- `GET /health` - Health check

See full API docs at `http://localhost:8000/docs`

## Environment Variables Required

### Google Gemini
- `GEMINI_API_KEY` - Get from https://makersuite.google.com/app/apikey

### Qdrant Cloud
- `QDRANT_URL` - Your cluster URL from https://cloud.qdrant.io/
- `QDRANT_API_KEY` - API key from Qdrant dashboard

### Neon Postgres
- `NEON_DATABASE_URL` - Connection string from https://neon.tech/

## Architecture

```
Browser (Docusaurus) → FastAPI Backend → Google Gemini API
                            ↓              ↓
                       Neon Postgres  Qdrant Cloud
                       (metadata)     (vectors)
```

**AI Models**:
- Embeddings: `models/embedding-001` (768 dimensions)
- Chat: `gemini-1.5-flash`

## Next Steps

1. **Integrate Chatbot UI**: Add OpenAI ChatKit component to Docusaurus
2. **Connect Frontend to Backend**: Wire up query endpoint to chatbot
3. **Test End-to-End**: Ask questions, highlight text, verify responses
4. **Deploy**: Deploy frontend to Vercel, backend to Railway/Render

## Troubleshooting

**Backend won't start**:
- Check `.env` file exists with all required keys
- Verify Python version ≥ 3.9

**CORS errors**:
- Ensure frontend runs on `http://localhost:3000`
- Update `allow_origins` in `backend/main.py` if using different port

**Embedding fails**:
- Verify Gemini API key is valid and enabled
- Check API quota/rate limits at https://console.cloud.google.com/apis/api/generativelanguage.googleapis.com

**Database connection fails**:
- Test Neon connection string separately
- Ensure database is not paused (Neon auto-pauses after inactivity)

## Documentation

- **Specification**: `specs/001-selection-aware-rag/spec.md`
- **Architecture Plan**: `specs/001-selection-aware-rag/plan.md`
- **Constitution**: `.specify/memory/constitution.md`
- **Backend README**: `backend/README.md`

## Support

For issues or questions, refer to the specification and plan documents in `specs/001-selection-aware-rag/`.
