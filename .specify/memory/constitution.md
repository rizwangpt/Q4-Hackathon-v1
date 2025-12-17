<!--
Sync Impact Report:
Version Change: Initial → 1.0.0
Modified Principles: Initial creation
Added Sections: Core Principles (5 principles), Content Standards, Tech Stack, Governance
Removed Sections: None
Templates Requiring Updates:
  - ✅ plan-template.md: No updates needed (initial constitution)
  - ✅ spec-template.md: No updates needed (initial constitution)
  - ✅ tasks-template.md: No updates needed (initial constitution)
Follow-up TODOs: None
-->

# Physical AI & Humanoid Robotics Constitution

## Core Principles

### I. Modular Book Structure (NON-NEGOTIABLE)
Content MUST follow exactly 4 modules: ROS 2, Digital Twin, NVIDIA Isaac, and Vision-Language-Action (VLA). Each module is self-contained with clear learning objectives. No additional modules permitted for hackathon scope.

**Rationale**: Fixed structure ensures project completion within hackathon timeline and maintains focused scope.

### II. One-Page Rule
Each module content limited to maximum 1 page (one markdown file). Content MUST be concise, actionable, and include only essential concepts, code examples, and practical exercises.

**Rationale**: Hackathon constraints require rapid content creation and consumption; brevity forces prioritization of core concepts.

### III. RAG-First Architecture
The chatbot MUST use OpenAI embeddings + retrieval to answer questions exclusively from:
- Book content (4 module pages)
- User-highlighted text stored in vector database

No hallucinated answers outside source material permitted. All responses must cite source sections.

**Rationale**: Ensures accuracy, traceability, and hackathon demo reliability; grounded responses build trust.

### IV. Lightweight Tech Stack
Technology choices locked for hackathon:
- **Frontend**: Docusaurus (documentation site + book hosting)
- **Backend**: FastAPI (API endpoints, RAG orchestration)
- **Databases**: Neon DB (PostgreSQL for metadata), Qdrant Cloud (vector storage for embeddings)
- **AI**: OpenAI API (embeddings, completions)

No substitutions without documented justification.

**Rationale**: Pre-selected stack eliminates decision paralysis; proven tools reduce integration risk.

### V. Rapid Iteration Over Perfection
Prioritize working features over comprehensive coverage. MVP features:
1. 4-module book rendered in Docusaurus
2. Text highlighting + storage
3. RAG chatbot answering from content
4. Basic conversation history

**Rationale**: Hackathon success requires demonstrable progress; polish is secondary to functionality.

## Content Standards

Each module page MUST include:
- **Title + Learning Objectives** (2-3 bullets)
- **Core Concepts** (200-300 words max)
- **Practical Example** (code snippet or architecture diagram)
- **Quick Exercise** (1-2 actionable tasks)
- **Further Resources** (3-5 curated links)

Avoid: lengthy theory, multiple implementation approaches, non-essential background.

## Tech Stack

### Frontend (Docusaurus)
- Book content served as documentation pages
- Custom React component for text highlighting
- Chatbot UI integrated as plugin/component

### Backend (FastAPI)
- `/embed` endpoint: Process new content → OpenAI embeddings → Qdrant
- `/query` endpoint: User question → RAG retrieval → OpenAI completion → Response
- `/highlights` CRUD: Store/retrieve user highlights in Neon DB

### Databases
- **Neon DB**: User sessions, highlights, metadata
- **Qdrant Cloud**: Vector embeddings of book content + highlights

### Integration
- FastAPI backend exposes REST API
- Docusaurus frontend calls API for chatbot interactions
- Highlighting triggers backend storage + embedding pipeline

## Governance

**Amendment Process**: Constitution changes require documented justification + scope impact analysis. During hackathon, only scope reductions permitted (not expansions).

**Compliance**: Every feature PR must verify alignment with:
- One-page content limit (Principle II)
- RAG-only responses (Principle III)
- Tech stack adherence (Principle IV)

**Version**: 1.0.0 | **Ratified**: 2025-12-17 | **Last Amended**: 2025-12-17
