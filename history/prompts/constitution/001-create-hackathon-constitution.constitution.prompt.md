---
id: 001
title: Create hackathon constitution
stage: constitution
date: 2025-12-17
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: unknown
command: /sp.constitution
labels: ["constitution", "hackathon", "physical-ai", "robotics", "initialization"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A (documentation artifact)
---

## Prompt

Create a constitution for "Physical AI & Humanoid Robotics".
Constraint: Keep it very short and to the point for a hackathon.
- Book Structure: 4 Modules (ROS 2, Digital Twin, NVIDIA Isaac, VLA).
- Content Length: Max 1 page/markdown file per module.
- Tech Stack: Docusaurus, FastAPI, Neon DB, Qdrant Cloud.
- RAG Rule: Bot must use OpenAI to answer from book content and highlighted text.

## Response snapshot

Created constitution v1.0.0 with 5 core principles:
1. Modular Book Structure (NON-NEGOTIABLE) - Fixed 4 modules: ROS 2, Digital Twin, NVIDIA Isaac, VLA
2. One-Page Rule - Max 1 markdown file per module for rapid development
3. RAG-First Architecture - OpenAI-powered chatbot answering only from book content + user highlights
4. Lightweight Tech Stack - Locked stack: Docusaurus, FastAPI, Neon DB, Qdrant Cloud, OpenAI API
5. Rapid Iteration Over Perfection - MVP-focused with 4 core features

Added Content Standards section defining required elements per module page (learning objectives, core concepts, practical example, exercise, resources).

Added Tech Stack section with architectural details for frontend (Docusaurus), backend (FastAPI endpoints), databases (Neon DB for metadata, Qdrant for vectors), and integration approach.

Added Governance section with amendment process and compliance requirements.

## Outcome

- ✅ Impact: Initial constitution established for hackathon project with clear scope constraints and technical guardrails
- 🧪 Tests: N/A (governance document)
- 📁 Files: Created .specify/memory/constitution.md with complete placeholders filled
- 🔁 Next prompts: /sp.specify (create feature specs aligned with constitution), content creation for 4 modules
- 🧠 Reflection: Constitution balances hackathon speed requirements with quality standards; 5 principles provide clear decision framework without over-engineering

## Evaluation notes (flywheel)

- Failure modes observed: None; template fully populated on first pass
- Graders run and results (PASS/FAIL): Manual validation - PASS (no placeholders remaining, all sections coherent)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Monitor if one-page constraint proves too restrictive during content creation; may need amendment for complex modules
