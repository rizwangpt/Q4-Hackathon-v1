# Migration to Google Gemini API

**Date**: 2025-12-17
**Version**: 2.0.0

## Overview

The backend has been migrated from OpenAI to Google Gemini API for both embeddings and chat completions.

## Key Changes

### API Migration

| Component | Before (OpenAI) | After (Gemini) |
|-----------|----------------|----------------|
| Embedding Model | text-embedding-3-small | models/embedding-001 |
| Embedding Dimensions | 1536 | 768 |
| Chat Model | gpt-4o-mini | gemini-1.5-flash |
| API Key | OPENAI_API_KEY | GEMINI_API_KEY |
| Python Package | openai==1.3.0 | google-generativeai==0.3.2 |

### Code Changes

#### Embeddings
```python
# Before (OpenAI)
response = openai.embeddings.create(
    model="text-embedding-3-small",
    input=text
)
embedding = response.data[0].embedding

# After (Gemini)
result = genai.embed_content(
    model="models/embedding-001",
    content=text,
    task_type="retrieval_document"  # or "retrieval_query" for queries
)
embedding = result['embedding']
```

#### Chat Completions
```python
# Before (OpenAI)
response = openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
)
answer = response.choices[0].message.content

# After (Gemini)
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction=system_prompt
)
response = model.generate_content(user_prompt)
answer = response.text
```

### Functional Improvements

1. **Optimized Retrieval**: Separate embedding functions for documents (`task_type="retrieval_document"`) vs queries (`task_type="retrieval_query"`)

2. **Better Citations**: Module names now mapped to "Module 1-4" format in responses:
   - `module1-ros2` → `Module 1`
   - `module2-digital-twin` → `Module 2`
   - `module3-nvidia-isaac` → `Module 3`
   - `module4-vla` → `Module 4`

3. **Concise Technical Answers**: System instruction explicitly requests concise technical responses with module citations

### Qdrant Collections

**IMPORTANT**: Existing Qdrant collections with 1536-dimensional vectors are incompatible with Gemini's 768-dimensional embeddings.

The backend automatically creates new collections on startup with correct dimensions. You must re-index content:

```bash
# After starting the server
curl -X POST http://localhost:8000/embed
```

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get Gemini API Key**:
   - Visit https://makersuite.google.com/app/apikey
   - Create a new API key
   - Enable the Generative Language API

3. **Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env and set GEMINI_API_KEY
   ```

4. **Run Server**:
   ```bash
   uvicorn main:app --reload
   ```

5. **Index Content**:
   ```bash
   curl -X POST http://localhost:8000/embed
   ```

## Testing

Test the migration with sample queries:

```bash
# Test query endpoint
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are ROS 2 nodes?",
    "session_id": "test-session-123"
  }'
```

Expected response should cite "Module 1" (ROS 2 module).

## Performance Comparison

| Metric | OpenAI | Gemini | Notes |
|--------|--------|--------|-------|
| Embedding Dimensions | 1536 | 768 | Smaller vectors = faster search |
| Embedding Cost | $0.02/1M tokens | Free (with quota) | Significant cost savings |
| Chat Cost | $0.15/1M input | Free (with quota) | Significant cost savings |
| Rate Limits | 3000 RPM | 60 RPM (free tier) | May need upgrade for production |

## Known Limitations

1. **Token Count**: Gemini doesn't provide token usage in the same format as OpenAI. The `tokens_used` field in `/query` response is now `null`.

2. **Rate Limits**: Free tier has lower rate limits (60 requests/minute vs 3000 for OpenAI paid).

3. **Embedding Size**: 768 dimensions may have slightly different retrieval characteristics than 1536. Monitor retrieval quality.

## Rollback Procedure

If you need to rollback to OpenAI:

1. Restore previous versions of files from git history
2. Update `requirements.txt` to use `openai==1.3.0`
3. Set `OPENAI_API_KEY` in `.env`
4. Recreate Qdrant collections with 1536 dimensions
5. Re-index content

## Support

For issues related to:
- Gemini API: https://ai.google.dev/docs
- Embeddings: https://ai.google.dev/api/embeddings
- Chat: https://ai.google.dev/api/generate-content
