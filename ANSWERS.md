# Assignments 2 and 3 – Answers

Candidate: Soumyadeep Sarkar · Role: AI Security Engineer Trainee, AccuKnox

## Assignment 2

### 1. Self-rating (A = can code independently, B = under supervision, C = little understanding)

| Area | Rating | Basis |
|------|--------|-------|
| LLM | A | Built RAG services and an agent with LangGraph, prompting and grounding checks |
| AI (applied / agents) | A | Agent projects with tool use, memory and evals |
| ML | A | Classical models (Random Forest classifiers, recommendation) in several repos |
| Deep Learning | B | Comfortable using and fine-tuning ideas, but less hands-on training from scratch |

### 2. Key architectural components of an LLM chatbot (high level)

```
User -> UI/API -> Guardrails (in) -> Orchestrator -> Retriever -> Vector DB
                                         |  ^                        |
                                         v  |<----- context ---------+
                                       LLM (prompt + context + history)
                                         |
                                  Guardrails (out) -> Response -> Logging/Eval
```

1. **Interface and API layer** – web or chat UI plus an API (e.g. FastAPI) with authentication, rate limits and streaming.
2. **Input guardrails** – prompt-injection and jailbreak detection, PII redaction, topic and policy checks before anything reaches the model.
3. **Orchestrator** – decides the flow: plain answer, retrieval, or tool call. Frameworks like LangGraph model this as a state graph.
4. **Conversation memory** – short-term turns in the prompt, summarised or stored long-term memory, scoped per user or tenant.
5. **Retrieval (RAG)** – documents are cleaned, chunked, embedded and stored in a vector database. At query time the question is embedded, the top-k chunks are retrieved (optionally hybrid keyword + vector, then reranked) and added to the prompt.
6. **LLM** – a hosted or self-hosted model, called with a system prompt, retrieved context and history. Temperature, token limits and model choice trade off cost, latency and quality.
7. **Tools / agents** – function calls to APIs, databases or code execution, with strict permissions because a tool call is where an injected prompt becomes a real action.
8. **Output guardrails** – check that the answer is grounded in the retrieved sources, filter unsafe content, and attach citations.
9. **Observability and evaluation** – log prompts, retrieved chunks, latency, cost and user feedback; run offline evals (faithfulness, relevance) and regression tests on every change.

### 3. Vector databases

**What they are.** An LLM or embedding model turns text, images or logs into a vector, a list of numbers where similar meaning means a small distance. A vector database stores these vectors and answers "which stored items are closest to this query vector?" quickly. Comparing against every vector is O(n), so they use approximate nearest neighbour (ANN) indexes such as HNSW (a layered graph, fast and accurate, memory hungry), IVF (cluster then search a few clusters) and product quantisation (compression to save memory). Distance is usually cosine similarity, dot product or Euclidean. Beyond search, they also provide metadata filtering, updates and deletes, persistence and scaling, which a plain array or FAISS index does not.

**Hypothetical problem.** A security team wants a semantic search and RAG assistant over about 2 million chunks of incident reports, runbooks and policy documents. The data is multi-tenant, so each customer must only see their own data, and it is sensitive, so it must stay in the company's own infrastructure.

**Choice: Qdrant (self-hosted).**
- **Filtering during search.** Tenant isolation needs a filter on every query. Qdrant applies payload filters inside the HNSW traversal, so filtered queries stay fast and accurate instead of filtering after the fact.
- **Self-hosting.** Open source and runs in our own cluster or Kubernetes, so sensitive data never leaves our environment.
- **Scale and cost.** Supports quantisation and on-disk vectors to keep memory affordable at millions of vectors, plus sharding and replication when it grows.
- **Hybrid search.** Supports sparse and dense vectors, which helps for exact terms like CVE IDs and rule names.

**Alternatives considered.**
- *pgvector* is simplest if the team already runs Postgres and stays below a few million vectors, but is weaker for heavy filtered search at scale.
- *Pinecone* is fully managed and easy, but data leaves our infrastructure.
- *Chroma* is great for prototypes (I used it in ProdIntel-Analyst) but not what I'd run for multi-tenant production.
- *FAISS* is a library rather than a database, with no filtering or persistence on its own.

## Assignment 3

**Project I'm proud of:** AGENT_GUARD_AI – https://github.com/Soumyadeep143/AGENT_GUARD_AI

**Why it's hard (3 lines):**
1. Detecting malicious prompts has to be accurate enough to block real attacks without blocking legitimate users, and it has to add very little latency to every request.
2. It enforces separate policies, risk scores and audit trails for each tenant, so one customer's rules and data must never leak into another's.
3. Attackers keep changing their wording, so the firewall, policy engine and anomaly detection have to be layered and tested continuously, not written once.
