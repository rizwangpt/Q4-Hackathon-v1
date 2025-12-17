# Architecture Plan: Selection-Aware RAG System

**Feature**: 001-selection-aware-rag
**Created**: 2025-12-17
**Status**: Implementation Ready
**Related Spec**: [spec.md](./spec.md)

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Browser (User Interface)                  │
│  ┌────────────────────┐         ┌─────────────────────────┐ │
│  │  Docusaurus Pages  │◄────────┤  Text Selection Hook    │ │
│  │  (Book Content)    │         │  (Root.js)              │ │
│  └─────────┬──────────┘         └──────────┬──────────────┘ │
│            │                               │                 │
│  ┌─────────▼──────────────────────────────▼──────────────┐  │
│  │           Chatbot UI Component                         │  │
│  │           (OpenAI ChatKit Integration)                 │  │
│  └─────────┬──────────────────────────────────────────────┘  │
└────────────┼─────────────────────────────────────────────────┘
             │ HTTP/REST
             │
┌────────────▼─────────────────────────────────────────────────┐
│                    Backend (FastAPI)                          │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  /embed      - Index book content → embeddings       │    │
│  │  /query      - RAG: retrieve + generate answer       │    │
│  │  /highlight  - Store user selections                 │    │
│  └──────┬────────────────────┬──────────────────┬───────┘    │
└─────────┼────────────────────┼──────────────────┼────────────┘
          │                    │                  │
    ┌─────▼──────┐      ┌──────▼────────┐  ┌─────▼──────────┐
    │  OpenAI    │      │  Qdrant Cloud │  │  Neon Postgres │
    │  API       │      │  (Vectors)    │  │  (Metadata)    │
    └────────────┘      └───────────────┘  └────────────────┘
```

### Directory Structure

```
hackathon1-q4/
├── docs/                          # Book content (Docusaurus)
│   ├── module1-ros2.md           # ROS 2 fundamentals
│   ├── module2-digital-twin.md   # Digital Twin concepts
│   ├── module3-nvidia-isaac.md   # NVIDIA Isaac platform
│   └── module4-vla.md            # Vision-Language-Action
├── src/
│   └── theme/
│       └── Root.js               # Text selection hook
├── backend/                       # FastAPI application
│   ├── main.py                   # API endpoints
│   ├── requirements.txt          # Python dependencies
│   └── .env.example              # Environment template
└── specs/001-selection-aware-rag/
    ├── spec.md
    └── plan.md (this file)
```

## Key Decisions

### Decision 1: Monorepo Structure with Separate Backend

**Context**: Need to integrate Docusaurus frontend with FastAPI backend.

**Options Considered**:
1. Monorepo with /backend subdirectory (chosen)
2. Separate repositories
3. Backend as Docusaurus plugin

**Decision**: Monorepo with /backend subdirectory

**Rationale**:
- Simplifies deployment for hackathon demo
- Shared git history for frontend/backend changes
- Easy local development (run both services simultaneously)
- Avoids Docusaurus plugin complexity for rapid prototyping

**Tradeoffs**:
- Mixed language codebase (JavaScript + Python)
- Separate dependency management (npm + pip)
- Two development servers required

### Decision 2: Session-Based User Identity (No Auth)

**Context**: Need to isolate user highlights and conversations.

**Options Considered**:
1. Session cookies with no authentication (chosen)
2. JWT-based authentication
3. No user isolation (shared highlights)

**Decision**: Session cookies with no authentication

**Rationale**:
- Fastest implementation for hackathon timeline
- Sufficient for demo purposes
- Browser-managed session persistence
- Avoids registration flow complexity

**Tradeoffs**:
- Highlights lost on session expiry/browser clear
- No cross-device persistence
- Limited security for production use

### Decision 3: Client-Side Text Selection Capture

**Context**: Need to detect when users highlight text in book pages.

**Options Considered**:
1. Custom Root.js hook with window.getSelection() (chosen)
2. Docusaurus plugin with DOM listeners
3. Markdown renderer plugin modification

**Decision**: Custom Root.js hook with window.getSelection()

**Rationale**:
- Root.js executes on all pages (global coverage)
- Direct browser API access (no parsing required)
- Lightweight implementation (<50 lines)
- Compatible with Docusaurus v2/v3

**Tradeoffs**:
- Requires user action (button/keyboard) to save highlight
- Browser-specific selection API differences
- May conflict with existing selection features

### Decision 4: OpenAI text-embedding-3-small Model

**Context**: Need embedding model for book content and highlights.

**Options Considered**:
1. text-embedding-3-small (chosen)
2. text-embedding-3-large
3. text-embedding-ada-002 (legacy)

**Decision**: text-embedding-3-small

**Rationale**:
- 1536 dimensions (good balance of accuracy/cost)
- 8192 token context window (sufficient for module pages)
- 5x cheaper than ada-002
- Optimal for hackathon budget constraints

**Tradeoffs**:
- Slightly lower accuracy than -large variant
- Requires chunking for longer passages
- Model version may change (OpenAI updates)

## Data Flow

### Flow 1: Book Content Indexing (Startup)

1. FastAPI startup event reads `/docs/*.md` files
2. Split content into chunks (max 8192 tokens with 200 token overlap)
3. Generate embeddings via OpenAI API (text-embedding-3-small)
4. Store in Qdrant Cloud with metadata:
   - `module`: filename (e.g., "module1-ros2")
   - `section`: markdown heading hierarchy
   - `chunk_index`: position in document
   - `text`: original content

### Flow 2: User Question (RAG Query)

1. User types question in chatbot UI
2. Frontend sends POST /query with `{question, session_id}`
3. Backend generates question embedding
4. Query Qdrant for top 5 similar chunks (cosine similarity)
5. Retrieve user's highlights from Neon (by session_id)
6. Construct prompt with context:
   ```
   Context from book:
   [Retrieved chunks with citations]

   User's highlighted sections:
   [Highlighted text]

   Answer the question based ONLY on the context above.
   Question: {user_question}
   ```
7. Call OpenAI Chat Completions (gpt-4o-mini)
8. Return answer with source citations to frontend

### Flow 3: Text Highlighting

1. User selects text on page, clicks "Highlight" button
2. Root.js captures selection via `window.getSelection()`
3. Extract text, module reference, and position
4. Send POST /highlight with `{text, module, session_id}`
5. Backend stores in Neon Postgres (highlights table)
6. Backend generates embedding and stores in Qdrant with `user_id=session_id` metadata
7. Frontend updates UI to show visual highlight

## API Contracts

### POST /embed

**Purpose**: Index book content (triggered manually or on startup)

**Request**: None (reads from /docs directory)

**Response**:
```json
{
  "status": "success",
  "chunks_indexed": 42,
  "modules": ["module1-ros2", "module2-digital-twin", "module3-nvidia-isaac", "module4-vla"]
}
```

**Errors**:
- 500: Embedding generation failed
- 503: Qdrant Cloud unavailable

### POST /query

**Purpose**: Answer user question via RAG

**Request**:
```json
{
  "question": "What are ROS 2 nodes?",
  "session_id": "uuid-v4-string"
}
```

**Response**:
```json
{
  "answer": "ROS 2 nodes are...",
  "sources": [
    {"module": "module1-ros2", "section": "Nodes", "text": "..."}
  ],
  "tokens_used": 350
}
```

**Errors**:
- 400: Missing question or session_id
- 429: OpenAI rate limit
- 500: Generation failed

### POST /highlight

**Purpose**: Store user text selection

**Request**:
```json
{
  "text": "Selected text content",
  "module": "module1-ros2",
  "session_id": "uuid-v4-string"
}
```

**Response**:
```json
{
  "highlight_id": 123,
  "status": "stored"
}
```

**Errors**:
- 400: Text exceeds 8192 tokens
- 503: Database unavailable

## Database Schemas

### Neon Postgres

**Table: sessions**
```sql
CREATE TABLE sessions (
  session_id UUID PRIMARY KEY,
  created_at TIMESTAMP DEFAULT NOW(),
  last_activity TIMESTAMP DEFAULT NOW()
);
```

**Table: highlights**
```sql
CREATE TABLE highlights (
  id SERIAL PRIMARY KEY,
  session_id UUID REFERENCES sessions(session_id),
  module VARCHAR(100) NOT NULL,
  text TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX idx_highlights_session ON highlights(session_id);
```

**Table: conversations**
```sql
CREATE TABLE conversations (
  id SERIAL PRIMARY KEY,
  session_id UUID REFERENCES sessions(session_id),
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  sources JSONB,
  created_at TIMESTAMP DEFAULT NOW()
);
CREATE INDEX idx_conversations_session ON conversations(session_id);
```

### Qdrant Cloud

**Collection: book_content**
- Vector size: 1536 (text-embedding-3-small)
- Distance: Cosine
- Payload schema:
  ```json
  {
    "module": "string",
    "section": "string",
    "chunk_index": "integer",
    "text": "string",
    "type": "book_content"
  }
  ```

**Collection: user_highlights**
- Vector size: 1536
- Distance: Cosine
- Payload schema:
  ```json
  {
    "session_id": "string",
    "module": "string",
    "text": "string",
    "type": "user_highlight"
  }
  ```

## Non-Functional Requirements

### Performance
- Query response time: <3 seconds (P95)
- Embedding generation: <1 second per chunk
- Concurrent users: 50 without degradation
- Database connection pool: 10 connections

### Security
- CORS: Allow Docusaurus origin only
- Input validation: Max 500 chars for questions, 8192 tokens for highlights
- Rate limiting: 10 requests/minute per session
- API keys stored in environment variables (never committed)

### Observability
- Structured logging (JSON format)
- Log levels: INFO for requests, ERROR for failures
- Metrics: Request count, latency, error rate
- No sensitive data (questions, highlights) in logs

### Error Handling
- Graceful degradation: If Qdrant unavailable, return cached response or error message
- Retry logic: 3 retries with exponential backoff for OpenAI API
- User-facing errors: Plain language messages (no stack traces)

## Dependencies

### Backend (Python)
```
fastapi==0.104.1
uvicorn==0.24.0
openai==1.3.0
qdrant-client==1.7.0
psycopg2-binary==2.9.9
python-dotenv==1.0.0
pydantic==2.5.0
```

### Frontend (Node.js)
```
@docusaurus/core: ^3.0.0
@docusaurus/preset-classic: ^3.0.0
react: ^18.0.0
openai-chatkit: (to be integrated)
```

## Deployment Strategy

### Local Development
1. Start Docusaurus: `npm start` (port 3000)
2. Start FastAPI: `cd backend && uvicorn main:app --reload` (port 8000)
3. Configure CORS to allow localhost:3000

### Environment Variables
```
OPENAI_API_KEY=sk-...
QDRANT_URL=https://xxx.qdrant.io
QDRANT_API_KEY=...
NEON_DATABASE_URL=postgresql://user:pass@host/db
BACKEND_URL=http://localhost:8000  # Frontend config
```

### Hackathon Demo
- Frontend: Vercel or Netlify
- Backend: Railway or Render
- Databases: Qdrant Cloud (free tier), Neon (free tier)

## Testing Strategy

### Unit Tests
- Backend: pytest for endpoint logic
- Test embedding generation with mock OpenAI responses
- Test database queries with test fixtures

### Integration Tests
- End-to-end: Ask question → verify answer cites correct module
- Highlight flow: Select text → store → verify in next query
- Error cases: Invalid session_id, missing API keys

### Manual Testing Checklist
- [ ] Index 4 modules successfully
- [ ] Ask question about ROS 2, verify citation
- [ ] Highlight text in Digital Twin module
- [ ] Ask related question, verify highlight is prioritized
- [ ] Test in multiple browser sessions (isolation)
- [ ] Verify no hallucination (question outside book content)

## Risks and Mitigations

### Risk 1: OpenAI API Rate Limits
**Impact**: Users cannot get answers during demo
**Likelihood**: Medium (hackathon concurrent usage)
**Mitigation**:
- Implement request queue with rate limiting
- Cache common questions
- Use gpt-4o-mini (higher rate limits than gpt-4)

### Risk 2: Qdrant Free Tier Limits
**Impact**: Cannot store all embeddings
**Likelihood**: Low (4 modules = ~100 chunks)
**Mitigation**:
- Monitor collection size
- Optimize chunking strategy (larger chunks)
- Upgrade to paid tier if needed ($25/month)

### Risk 3: Text Selection UX Complexity
**Impact**: Users don't understand how to highlight
**Likelihood**: Medium (non-obvious UI)
**Mitigation**:
- Add visual tutorial on first visit
- Show toast notification on successful highlight
- Provide keyboard shortcut (Ctrl+H)

## Success Metrics

Aligned with spec.md success criteria:

- **SC-001**: Query response time <3s (monitored via backend logs)
- **SC-002**: 95% accuracy (manual testing with 20 test questions)
- **SC-003**: Zero hallucination (test with out-of-scope questions)
- **SC-004**: Highlights persist across refresh (browser testing)
- **SC-005**: Highlight influence <2s (timestamp comparison)
- **SC-006**: Indexing <60s (startup time measurement)
- **SC-007**: 5-turn context (conversation history testing)
- **SC-008**: 50 concurrent users (load testing with k6)

## Implementation Phases

### Phase 1: Backend Foundation (P1)
- Set up FastAPI project structure
- Implement /embed endpoint with OpenAI + Qdrant
- Create database schemas in Neon
- Test embedding generation

### Phase 2: RAG Query (P1)
- Implement /query endpoint
- Integrate retrieval + generation pipeline
- Add conversation history storage
- Test with sample questions

### Phase 3: Content Creation (P1)
- Write 4 module markdown files (<200 words each)
- Structure with clear headings for chunking
- Add to Docusaurus docs/

### Phase 4: Text Highlighting (P2)
- Create Root.js selection hook
- Implement /highlight endpoint
- Add visual highlight UI in Docusaurus
- Test highlight → query flow

### Phase 5: Integration & Polish (P3)
- Integrate OpenAI ChatKit UI
- Connect frontend to backend endpoints
- Add error handling and loading states
- End-to-end testing

## Open Questions

None at this time. All requirements from spec.md are addressed in this plan.
