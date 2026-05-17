# GitHub Dev Card Generator 🃏🤖

An AI-powered web application that transforms a developer's GitHub profile into a premium, shareable identity card. Built to demonstrate **Agentic Systems Engineering**, this project highlights how to bridge the gap between autonomous AI orchestration and robust, production-ready web architecture.

## 🎯 Systems Thinking & Architecture

This application was engineered with a focus on **resilient agentic design**. Rather than using a rigid, hardcoded pipeline, the core business logic is driven by an autonomous AI agent (powered by Gemini and the Google Agent Development Kit). 

The system provides the agent with a suite of discrete tools—web scraping, semantic analysis, HTML generation, and file I/O. The agent dynamically orchestrates these tools to accomplish the user's goal.

### Key Architectural Highlights:

* **Autonomous Orchestration:** The AI agent acts as the system's "brain," deciding the sequence of tool executions required to ingest raw GitHub data, summarize a developer's technical identity, and assemble a customized, responsive UI card.
* **Model Context Protocol (MCP) Integration:** The agent's capabilities are provided via an MCP server integration. This standardizes the tool interfaces (scraping, analyzing, HTML generation), allowing the agent to dynamically interact with external data sources and execution environments.
* **Contextual Memory & Sessions:** The system implements `InMemorySessionService` and `InMemoryMemoryService` using the Google ADK. By mapping the GitHub username to a unique session ID, the agent maintains state and history across multiple interactions, enabling multi-turn conversational context.
* **Deterministic Fallback Pipeline (Graceful Degradation):** Recognizing that LLM orchestration can be vulnerable to API rate limits (HTTP 429) or unexpected generation failures, the system implements a strict fallback strategy. If the agent's orchestration fails, the backend seamlessly drops down to a deterministic, sequential Python pipeline that guarantees delivery of the Dev Card. The system also actively surfaces the original orchestration error to the frontend console for observability and debugging.
* **Stateless Cloud Deployment:** The application is decoupled into a static Nginx frontend and a FastAPI backend. Both are fully Dockerized and deployed to **Google Cloud Run**, natively parsing dynamic environment ports (`$PORT`) to scale seamlessly from zero.
* **Dynamic Environment Injection:** Frontend routing variables are injected dynamically via `envsubst` at container runtime, utilizing exact string matching (`envsubst '${BACKEND_URL}'`) to prevent the corruption of client-side JavaScript template literals.

## 🛠️ Technology Stack

**Backend (The Agentic Layer):**
- **Python 3.12** & **FastAPI** for high-performance async API routing.
- **Google ADK (Agent Development Kit)** for managing agent sessions, memory, and autonomous tool execution.
- **Gemini AI** for semantic analysis and decision-making.
- **Uvicorn** as the ASGI server.

**Frontend (The Presentation Layer):**
- **Vanilla HTML/CSS/JS** designed with a premium, sleek dark-mode aesthetic (Inter font, custom CSS variables, micro-animations).
- **Blob isolation** via `iframe` rendering for secure, styled previewing.
- **Nginx (Alpine)** for lightweight, blazing-fast static file serving.

**Infrastructure:**
- **Docker** for containerization.
- **Google Cloud Run** for serverless deployment.

## 🚀 How the Flow Works

1. **User Input:** The client submits a GitHub username via a highly responsive UI.
2. **Agent Activation:** The FastAPI backend initializes a unique session and prompts the `github_card_agent`.
3. **Tool Execution:** The agent autonomously decides to invoke tools to:
   - Scrape public GitHub repository data.
   - Analyze the developer's core competencies and coding patterns.
   - Generate the raw HTML structure for the Dev Card.
   - Save the artifact to the server.
4. **Delivery:** The generated card is securely streamed back to the frontend as a Blob, isolating it in a safe `iframe` for preview and providing a one-click download.
