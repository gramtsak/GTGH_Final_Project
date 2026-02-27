# 🧠 The AI Course Architect  
### A Graph-Orchestrated Multi-Agent Educational System

---

## 1. System Overview

The AI Course Architect is a fully self-hosted, graph-driven, multi-agent system that autonomously generates structured educational courses from a single high-level topic.

The system combines:

- LangGraph orchestration
- Explicit state management
- Neo4j knowledge persistence
- Tool-augmented research agents
- Local LLM content synthesis
- Stream-based UI feedback

It is designed as a deterministic, inspectable, and extensible AI pipeline rather than a monolithic LLM wrapper.

---

## 2. High-Level Architecture


---

## 3. Architectural Principles

### 3.1 Graph as Memory, Not Storage

Neo4j is not used as a simple database.  
It is the canonical source of truth for:

- Course hierarchy
- Lesson-level research
- Generated educational content
- Caching flags
- Incremental generation tracking

This enables:

- Idempotent execution
- Resume capability
- Incremental enrichment
- Persistent knowledge reuse

---

### 3.2 Explicit State Orchestration (LangGraph)

The system does not rely on hidden LLM chains.

Instead, it uses a structured `AgentState` object containing:

- input
- topic
- current_phase
- lessons
- course_structure_json
- current_lesson_index
- total_lessons
- is_cached
- errors

Each node in the LangGraph:

- Receives state
- Mutates state
- Emits events
- Passes deterministic state forward

This ensures:

- Controlled execution order
- Debuggable transitions
- Transparent agent boundaries
- Streamable progress updates

---

## 4. Multi-Agent Design

The system follows a functional specialization model.

### 4.1 Deconstructor Agent

Responsibility: Curriculum Structuring

Input:
- High-level topic string

Output:
- Structured JSON course schema
- Neo4j nodes:
  - Course
  - Module
  - Lesson

Design Decisions:
- Separation of structure from content
- Graph-first modeling before enrichment
- Deterministic hierarchy creation

---

### 4.2 Librarian Agent

Responsibility: Research Enrichment

Reads:
- Lesson nodes from Neo4j

Per Lesson:
- Executes tool pipeline:
  - Wikipedia API
  - ArXiv search
  - DuckDuckGo
- Aggregates structured raw knowledge
- Writes `raw_content` property

Graph-Based Caching Strategy:

Each lesson includes:
- `is_cached` flag

If raw research exists:
- External API calls are skipped
- System remains idempotent

Benefits:
- Reduces API calls
- Enables resume execution
- Supports incremental graph enrichment

---

### 4.3 Professor Agent

Responsibility: Educational Synthesis

Reads:
- Structured lesson
- Associated raw research

Generates:
- `generated_content`
- `quiz_json`

Output Strategy:

1. Structured explanation section
2. Structured JSON quiz format
3. Validation & sanitation layer
4. Fallback regex extraction for malformed LLM output

Writes:
- Final generated content back to Neo4j

Pipeline:

---

## 5. Knowledge Graph Schema

Node Types:
- Course
- Module
- Lesson

Relationships:
- (Course)-[:HAS_MODULE]->(Module)
- (Module)-[:HAS_LESSON]->(Lesson)

Lesson Properties:
- title
- description
- raw_content
- generated_content
- quiz_json
- is_cached

Why Graph Over Relational?

- Natural representation of hierarchy
- Easy traversal
- Extensible to prerequisites, dependencies
- Supports curriculum reasoning extensions

---

## 6. Streaming Execution Model

The system uses stream-based execution:

- Each agent emits events
- UI reacts in real time
- Status updates rendered incrementally

This enables:

- Transparent pipeline execution
- Fine-grained debugging
- Observability of agent transitions

---

## 7. Failure Handling & Robustness

- Structured state error collection
- JSON validation layer
- Regex fallback for malformed LLM output
- Idempotent graph writes
- Incremental execution design

The architecture tolerates partial failures without corrupting graph state.

---

## 8. Scalability Considerations

Although local-first, the architecture supports:

- Horizontal scaling of agents
- Async lesson-level processing
- Distributed research workers
- Graph sharding
- Model swapping (LLM abstraction layer)

The workflow design is modular and composable.

---

## 9. Technical Stack

| Layer | Technology |
|-------|------------|
| Orchestration | LangGraph |
| Agent Logic | LangChain |
| LLM | Ollama (local) |
| Graph Memory | Neo4j |
| UI | Streamlit |
| Packaging | pyproject.toml |

---

## 10. Local-First Design

This system is:

- Fully self-hosted
- No cloud LLM APIs required
- Privacy-first
- Docker-compatible
- Offline-capable
