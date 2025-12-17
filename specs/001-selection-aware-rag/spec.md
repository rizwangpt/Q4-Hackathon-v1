# Feature Specification: Selection-Aware RAG System

**Feature Branch**: `001-selection-aware-rag`
**Created**: 2025-12-17
**Status**: Implementation Ready
**Plan**: [plan.md](./plan.md)
**Input**: User description: "Setup feature specifications and workspace structure. Define Frontend: Docusaurus at root. Include a 'Chatbot' component that integrates OpenAI ChatKit. Define Backend: FastAPI in /backend. Endpoints: /embed (index docs), /query (RAG answer), /highlight (store in Neon). Define Vector Search: Qdrant Cloud integration for book content. Define Database: Neon Postgres for user sessions and highlighted text. Feature: 'Selection-Aware RAG' - When a user highlights text in the book, it should be sent to the backend to refine the chatbot's context."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Ask Questions About Book Content (Priority: P1)

A learner is reading the Physical AI & Humanoid Robotics book and wants to understand a concept better. They type a question into the chatbot, and the system retrieves relevant passages from the 4 modules (ROS 2, Digital Twin, NVIDIA Isaac, VLA) to provide an accurate, source-cited answer.

**Why this priority**: Core RAG functionality. Without this, the system has no value. This demonstrates the fundamental capability of answering questions from book content.

**Independent Test**: Can be fully tested by loading book content into the system, asking questions about specific topics (e.g., "What is ROS 2?"), and verifying that responses cite relevant sections from the book with accurate information.

**Acceptance Scenarios**:

1. **Given** book content is indexed, **When** user asks "What are the core components of ROS 2?", **Then** system returns answer with citations from the ROS 2 module
2. **Given** book content is indexed, **When** user asks a question not covered in the book, **Then** system responds "I don't have information about that in the book content" (no hallucination)
3. **Given** multiple relevant sections exist, **When** user asks a broad question, **Then** system synthesizes information from multiple modules and cites all relevant sources

---

### User Story 2 - Highlight Text for Enhanced Context (Priority: P2)

A learner finds a particularly important passage while reading and highlights it. The system stores this highlight and makes it available as enhanced context for future chatbot interactions, ensuring answers can reference what the user found important.

**Why this priority**: Differentiating feature that makes RAG "selection-aware". Builds on P1 by personalizing responses to user's learning focus. Still valuable without P3 but requires P1 to demonstrate value.

**Independent Test**: Can be tested by highlighting text in any module, verifying storage in database, then asking a question related to the highlighted content and confirming the chatbot prioritizes or references the highlighted section.

**Acceptance Scenarios**:

1. **Given** user is reading a module page, **When** user selects text and triggers highlight action, **Then** highlighted text is visibly marked and stored in the database
2. **Given** user has highlighted text about "Digital Twin architectures", **When** user asks "How do digital twins work?", **Then** chatbot response references or prioritizes the highlighted section
3. **Given** user highlights multiple sections across different modules, **When** user asks a cross-module question, **Then** chatbot can synthesize information from all relevant highlights

---

### User Story 3 - Maintain Conversation Context (Priority: P3)

A learner is having a multi-turn conversation with the chatbot about a complex topic. The system maintains context across questions, allowing follow-up questions without repeating information.

**Why this priority**: Enhances user experience but not essential for MVP. Users can work around by rephrasing questions. Requires P1 to be functional.

**Independent Test**: Can be tested by asking a series of related questions (e.g., "What is ROS 2?", then "How does it compare to ROS 1?", then "Show me an example") and verifying that later questions understand context from earlier exchanges.

**Acceptance Scenarios**:

1. **Given** user asks "What is a Digital Twin?", **When** user follows up with "Can you give an example?", **Then** system understands "example" refers to Digital Twin
2. **Given** user has a 5-turn conversation about NVIDIA Isaac, **When** user asks "What are the limitations?", **Then** system maintains context about Isaac throughout the conversation
3. **Given** user starts a new conversation, **When** user asks a question, **Then** previous conversation context is not carried over (fresh session)

---

### User Story 4 - Index Book Content at Deployment (Priority: P1)

When the system is deployed or book content is updated, administrators need the 4 module pages to be automatically processed, embedded, and stored in the vector database so they can be retrieved for RAG queries.

**Why this priority**: Prerequisite for P1 user story. Without indexed content, no questions can be answered. Must happen before user interaction.

**Independent Test**: Can be tested by deploying the system with the 4 module markdown files, triggering the indexing process, and verifying that all content is searchable via the query endpoint.

**Acceptance Scenarios**:

1. **Given** 4 module markdown files exist in Docusaurus docs folder, **When** indexing endpoint is triggered, **Then** all content is embedded and stored in Qdrant with module metadata
2. **Given** book content is updated, **When** re-indexing is triggered, **Then** vector database is updated with new embeddings while preserving existing user highlights
3. **Given** a module exceeds the embedding token limit, **When** indexing occurs, **Then** content is chunked appropriately with overlap for context preservation

---

### Edge Cases

- What happens when user highlights text longer than embedding model's token limit?
- How does system handle simultaneous highlights from the same user in different browser tabs?
- What happens when user asks a question while book content is being re-indexed?
- How does system handle malformed markdown or empty module files during indexing?
- What happens when Qdrant Cloud or Neon database is temporarily unavailable?
- How does system prevent highlights from one user being visible to another user?
- What happens when OpenAI API rate limits are hit during a user query?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST embed all 4 module pages (ROS 2, Digital Twin, NVIDIA Isaac, VLA) into vector representations using OpenAI embeddings API
- **FR-002**: System MUST store book content embeddings in Qdrant Cloud with metadata (module name, section, page position)
- **FR-003**: System MUST accept user questions via chatbot interface and perform semantic search against vector database
- **FR-004**: System MUST retrieve top-K most relevant passages from Qdrant based on query similarity (default K=5)
- **FR-005**: System MUST use OpenAI completions API to generate answers using retrieved context and cite source sections
- **FR-006**: System MUST never generate answers outside of retrieved book content (no hallucination)
- **FR-007**: System MUST persist user text highlights in Neon Postgres with user session ID, module reference, and timestamp
- **FR-008**: System MUST embed highlighted text and store embeddings in Qdrant with user-specific metadata
- **FR-009**: System MUST include user's highlighted text in retrieval context when answering their questions
- **FR-010**: System MUST maintain conversation history in Neon Postgres for context in multi-turn conversations (minimum 5 turns)
- **FR-011**: System MUST visually distinguish highlighted text in Docusaurus interface
- **FR-012**: System MUST support manual or triggered re-indexing of book content without losing user highlights
- **FR-013**: System MUST handle embedding chunking for content exceeding token limits (8192 tokens for text-embedding-3-small)
- **FR-014**: System MUST isolate user highlights and conversation history by session to prevent data leakage between users
- **FR-015**: System MUST return error messages to frontend when backend services (Qdrant, Neon, OpenAI) are unavailable

### Key Entities

- **Module Content**: Represents one of the 4 book modules (ROS 2, Digital Twin, NVIDIA Isaac, VLA). Attributes: module name, markdown content, embedding vectors, section hierarchy, word count.

- **User Highlight**: Represents text selected by a user while reading. Attributes: highlighted text, user session ID, module reference, position (start/end), timestamp, embedding vector.

- **Conversation Turn**: Represents one question-answer exchange. Attributes: user question, generated answer, retrieved passages (citations), user session ID, timestamp, token usage.

- **User Session**: Represents a user's interaction session. Attributes: session ID, creation timestamp, last activity timestamp, total highlights count, total questions count.

- **Embedding Chunk**: Represents a portion of content that was embedded. Attributes: original text, embedding vector, source reference (module + section), chunk index, token count.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users receive answers to questions about book content in under 3 seconds from query submission to response display
- **SC-002**: 95% of user questions about content explicitly in the book are answered with correct citations
- **SC-003**: Zero instances of chatbot generating information not present in the 4 module pages (no hallucination)
- **SC-004**: Users can highlight text with a single selection action, and highlights persist across page refreshes
- **SC-005**: Highlighted text influences chatbot responses within 2 seconds of highlighting action
- **SC-006**: System successfully indexes all 4 module pages (approximately 4 pages × 400 words = 1600 words total) in under 60 seconds
- **SC-007**: Chatbot maintains context for at least 5 consecutive question-answer turns without requiring users to repeat information
- **SC-008**: System handles 50 concurrent users asking questions without response time degradation beyond 10%

## Assumptions

- Users access the system via web browser (desktop or mobile)
- Book content is static markdown files in Docusaurus docs structure
- Average module page is approximately 400 words (as per constitution's one-page rule)
- User session is identified by browser session/cookie (no account creation required for MVP)
- OpenAI API quota is sufficient for expected user load during hackathon demo
- Qdrant Cloud free tier or basic plan provides sufficient storage and query performance
- Neon Postgres free tier provides sufficient storage for highlights and conversation history
- Text highlighting is triggered by user selection + button click or keyboard shortcut (not automatic)
- Conversation history is retained for duration of session but not persisted long-term
- System is in English language only for MVP
