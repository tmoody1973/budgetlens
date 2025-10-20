# Budget Explorer 🏛️

AI-powered civic budget analysis platform that makes government budgets accessible and understandable for citizens, students, and journalists.

## 🌟 Features

- **AI-Powered Chat Interface** - Ask questions about budgets in natural language
- **Dynamic Visualizations** - Auto-generated charts and graphs
- **Podcast Generation** - Create audio stories from budget data (5/10/15 min)
- **Multi-Agent System** - Specialized AI agents for different tasks
- **User Type Personalization** - Tailored experiences for citizens, students, and journalists
- **RAG-Powered Analysis** - Semantic search through budget documents

## 🏗️ Architecture

### Monorepo Structure
```
budgetlens/
├── frontend/          # Next.js 15 + CopilotKit
├── backend/           # Python + Google ADK agents
└── docs/              # Documentation
```

### Tech Stack

**Frontend:**
- Next.js 15.4.6 (App Router)
- React 19
- TypeScript
- Tailwind CSS + shadcn/ui
- CopilotKit (AG-UI integration)
- Supabase JS client

**Backend:**
- Python 3.10+
- Google ADK (Agent framework)
- FastAPI (API server)
- uv (package manager)

**Services:**
- Supabase (Database, Storage, Auth, pgvector)
- LLMWhisperer (Document processing)
- ElevenLabs (Text-to-speech)
- Gemini 2.5 Flash (LLM & embeddings)

## 🚀 Quick Start

### Prerequisites

- Node.js v20.x or later
- Python 3.10 or later
- uv package manager (`pip install uv`)
- Supabase account
- API keys for: Gemini, LLMWhisperer, ElevenLabs

### 1. Clone and Install

```bash
# Clone repository
git clone https://github.com/tarikmoody/budgetlens.git
cd budgetlens

# Install frontend dependencies
cd frontend
npm install

# Install backend dependencies
cd ../backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

### 2. Configure Environment Variables

**Frontend (.env.local):**
```bash
cp .env.local.example .env.local
# Edit .env.local with your Supabase credentials
```

**Backend (.env):**
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Set Up Supabase

1. Create a project at [supabase.com](https://supabase.com/)
2. Enable the `pgvector` extension
3. Run the database schema (see `docs/database-schema.sql`)
4. Create a storage bucket named `budgets`

### 4. Run Development Servers

**Terminal 1 - Backend:**
```bash
cd backend
source .venv/bin/activate
uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000)

## 📖 Documentation

- [Product Requirements Document](docs/prd.md)
- [UX Design Wireframes](docs/ux-design.md)
- [Implementation Guide](docs/budgetlens_guide.md)
- [Agentic System Guide](docs/agentic_guide.md)
- [LLMWhisperer Integration](docs/LLMWhisperer_guide.md)

## 🤖 Agent Architecture

### Chat Orchestrator
Main entry point that routes queries to specialized agents.

### Budget Analyzer
Answers questions about budgets using RAG and vector search.

**Tools:** `search_budget_vector_db`, `get_department_spending`, `compare_budgets`, `explain_budget_term`, `generate_chart_data`

### Document Processor
Processes uploaded budget PDFs (admin only).

**Tools:** `upload_to_supabase_storage`, `process_with_llmwhisperer`, `chunk_document`, `generate_embeddings`, `store_in_vector_db`

### Podcast Generator
Creates audio podcasts from budget data.

**Tools:** `analyze_budget_for_stories`, `generate_podcast_script`, `generate_audio_with_elevenlabs`, `create_podcast_metadata`

## 🧪 Testing

```bash
# Frontend tests
cd frontend
npm test

# Backend tests
cd backend
pytest
```

## 🚢 Deployment

### Frontend (Vercel)
1. Connect GitHub repository to Vercel
2. Set root directory to `frontend`
3. Add environment variables
4. Deploy

### Backend (Render/Railway)
1. Connect GitHub repository
2. Set root directory to `backend`
3. Build command: `uv pip install -e .`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables
6. Deploy

## 📝 License

MIT

## 🤝 Contributing

Contributions welcome! Please read our contributing guidelines first.

## 📧 Contact

For questions or feedback, please open an issue or contact the development team.

---

**Built with ❤️ using Google ADK, Next.js, and CopilotKit**
