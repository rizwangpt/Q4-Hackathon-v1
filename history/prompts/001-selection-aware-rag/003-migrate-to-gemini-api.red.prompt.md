---
id: 003
title: Migrate to Gemini API
stage: red
date: 2025-12-17
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-selection-aware-rag
branch: 001-selection-aware-rag
user: unknown
command: /sp.task
labels: ["implementation", "gemini", "api-migration", "embeddings", "chat"]
links:
  spec: specs/001-selection-aware-rag/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - backend/main.py
  - backend/requirements.txt
  - backend/.env.example
  - backend/README.md
  - GETTING_STARTED.md
tests:
  - N/A (implementation phase, testing pending)
---

## Prompt

Finalize backend/main.py using Google Gemini API.
1. Use 'google-generativeai' for embeddings (models/embedding-001) and chat (gemini-1.5-flash).
2. Use 'GEMINI_API_KEY' from .env for all AI calls.
3. Keep the /embed endpoint to index the 4 module markdown files into Qdrant.
4. Update /query endpoint to use Gemini to generate answers based on retrieved context.
5. Ensure the /highlight endpoint stores user-selected text in Neon Postgres and Qdrant.
6. Return concise technical answers citing the specific Module (1-4).

## Response snapshot

Migrated backend from OpenAI to Google Gemini API:

**Updated backend/main.py** (509 lines):
- Replaced `import openai` with `import google.generativeai as genai`
- Changed embedding model: OpenAI text-embedding-3-small (1536d) → Gemini embedding-001 (768d)
- Changed chat model: OpenAI gpt-4o-mini → Gemini gemini-1.5-flash
- Updated `generate_embedding()` to use `genai.embed_content()` with `task_type="retrieval_document"`
- Added `generate_query_embedding()` with `task_type="retrieval_query"` for optimal retrieval
- Updated `/query` endpoint to use `genai.GenerativeModel()` with system_instruction
- Updated Qdrant collection dimension from 1536 to 768
- Added module number mapping ("module1-ros2" → "Module 1") for cleaner citations
- Enhanced system prompt to enforce "cite specific Module (1-4)" requirement

**Key API Changes**:

OpenAI → Gemini equivalents:
```python
# Embeddings
openai.embeddings.create() → genai.embed_content(task_type="retrieval_document")

# Chat
openai.chat.completions.create() → genai.GenerativeModel(system_instruction=...).generate_content()
```

**Updated Configuration**:
- requirements.txt: Replaced `openai==1.3.0` with `google-generativeai==0.3.2`
- .env.example: Changed `OPENAI_API_KEY` to `GEMINI_API_KEY`
- Backend version bumped to 2.0.0
- GETTING_STARTED.md: Updated API key links and architecture diagram

**Embedding Dimension Change**:
- Qdrant collections now use 768 dimensions (Gemini) instead of 1536 (OpenAI)
- Requires re-creation of collections on startup (handled automatically)
- Existing Qdrant data will be incompatible (fresh indexing required)

**Functional Improvements**:
- Separate embedding functions for documents vs queries (optimizes retrieval accuracy)
- Module number citations ("Module 1-4") instead of file names in responses
- System instruction enforces concise, technical answers
- Health endpoint returns model information for debugging

## Outcome

- ✅ Impact: Complete migration to Gemini API with improved citation format and optimized retrieval
- 🧪 Tests: Ready for testing - run `/embed` to index with Gemini, then `/query` to verify answers cite Module numbers
- 📁 Files: Updated 5 files (main.py, requirements.txt, .env.example, README.md, GETTING_STARTED.md)
- 🔁 Next prompts: Test backend (`pip install -r requirements.txt`, set GEMINI_API_KEY, `uvicorn main:app`), verify embeddings work, test query citations
- 🧠 Reflection: Gemini embedding-001 produces half the dimensions (768 vs 1536) which may improve performance; task_type parameter enables better document/query differentiation; citation format now matches user requirement for "Module 1-4" references

## Evaluation notes (flywheel)

- Failure modes observed: None during migration; potential runtime issue if GEMINI_API_KEY not set (will fail on startup)
- Graders run and results (PASS/FAIL): Code syntax validation - PASS; API compatibility check pending runtime test
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Test if 768-dim embeddings retrieve relevant chunks as effectively as 1536-dim; if retrieval quality drops, consider using Gemini's larger embedding model (if available) or adjusting RETRIEVAL_TOP_K from 5 to 7
