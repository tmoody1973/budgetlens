# Budget Explorer Backend

Python backend for Budget Explorer using Google ADK agents.

## 🏗️ Architecture

### Agents
- **Chat Orchestrator** (`agents/chat_orchestrator.py`): Main routing agent that delegates to specialized sub-agents
- **Budget Analyzer** (`agents/budget_analyzer.py`): Core RAG-powered agent for budget analysis
- **Document Processor** (`agents/document_processor.py`): Handles PDF upload and RAG pipeline processing
- **Podcast Generator** (`agents/podcast_generator.py`): Creates audio narratives from budget data

### Budget Analysis Tools
- `search_budget_vector_db`: Semantic search across budget documents
- `get_department_spending`: Retrieve department-specific spending data
- `compare_budgets`: Compare budgets across years/jurisdictions
- `explain_budget_term`: Simplify budget terminology for different user types
- `generate_chart_data`: Generate formatted data for visualizations

### Document Processing Tools
- `upload_to_supabase_storage`: Upload PDFs to Supabase Storage
- `process_with_llmwhisperer`: Extract text from PDFs with multiple modes
- `extract_budget_metadata`: Extract jurisdiction, year, type, amount
- `chunk_document`: Semantic chunking by department/section
- `generate_embeddings`: Create vector embeddings with Gemini
- `store_in_vector_db`: Save chunks to pgvector database
- `update_processing_status`: Update document processing status

## 🚀 Setup

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install with uv
uv pip install -e .
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in:

```env
# Supabase
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# API Keys
GEMINI_API_KEY=your_gemini_api_key
LLMWHISPERER_API_KEY=your_llmwhisperer_key
ELEVENLABS_API_KEY=your_elevenlabs_key

# Server
PORT=8000
HOST=0.0.0.0
ENVIRONMENT=development
```

### 3. Test the Agents

```bash
# Test Budget Analyzer
python test_budget_analyzer.py

# Test Document Processor
python test_document_processor.py

# Test Podcast Generator
python test_podcast_generator.py

# Test Chat Orchestrator
python test_chat_orchestrator.py
```

Expected output:
```
✅ All tests passed! Agent is ready.
```

## 🧪 Testing

### Chat Orchestrator Agent
- ✅ Main routing agent with sub-agent delegation
- ✅ Automatic user type detection (citizen/student/journalist)
- ✅ Context management across conversations
- ✅ Coordinates 3 specialized sub-agents
- ✅ Intelligent task routing and delegation

### Budget Analyzer Agent
- ✅ 5 specialized tools for budget analysis
- ✅ User type personalization (citizen/student/journalist)
- ✅ RAG-powered semantic search
- ✅ Supabase pgvector integration
- ✅ Gemini 2.5 Flash LLM

### Document Processor Agent
- ✅ 7 document processing tools
- ✅ LLMWhisperer v2 integration for PDF text extraction
- ✅ Multiple processing modes (form, native_text, high_quality, low_cost)
- ✅ Intelligent semantic chunking by department
- ✅ Metadata extraction (jurisdiction, year, type, amount)
- ✅ Complete RAG pipeline (upload → extract → chunk → embed → store)

### Podcast Generator Agent
- ✅ 5 podcast generation tools
- ✅ ElevenLabs Text-to-Dialogue integration for natural conversations
- ✅ Story analysis and narrative discovery
- ✅ Two-host dialogue script generation
- ✅ Support for 5/10/15 minute podcast lengths
- ✅ Multiple styles (conversational, educational, investigative)
- ✅ Chapter markers and transcript generation

## 📁 Project Structure

```
backend/
├── agents/                        # Agent definitions
│   ├── __init__.py
│   ├── chat_orchestrator.py      # Chat Orchestrator agent (NEW)
│   ├── budget_analyzer.py        # Budget Analyzer agent
│   ├── document_processor.py     # Document Processor agent
│   └── podcast_generator.py      # Podcast Generator agent
├── tools/                         # Agent tools
│   ├── __init__.py
│   ├── budget_tools.py           # Budget analysis tools
│   ├── document_tools.py         # Document processing tools
│   └── podcast_tools.py          # Podcast generation tools
├── .env.example                  # Environment template
├── pyproject.toml                # Dependencies
├── test_budget_analyzer.py       # Budget Analyzer tests
├── test_document_processor.py    # Document Processor tests
├── test_podcast_generator.py     # Podcast Generator tests
├── test_chat_orchestrator.py     # Chat Orchestrator tests (NEW)
└── main.py                       # FastAPI server (coming next)
```

## 🔧 Tools Reference

### search_budget_vector_db

Performs semantic search using RAG across budget documents.

```python
{
    "query": "What is the police budget?",
    "budget_id": "uuid-here",
    "match_count": 5
}
```

### get_department_spending

Retrieves spending information for departments.

```python
{
    "budget_id": "uuid-here",
    "department_name": "Police Department"  # Optional
}
```

### compare_budgets

Compares two budgets side-by-side.

```python
{
    "budget_id_1": "uuid-2023",
    "budget_id_2": "uuid-2024",
    "comparison_type": "overview"  # or "departments", "trends"
}
```

### explain_budget_term

Explains budget terminology in user-appropriate language.

```python
{
    "term": "appropriation",
    "user_type": "citizen"  # or "student", "journalist"
}
```

### generate_chart_data

Generates formatted data for visualizations.

```python
{
    "budget_id": "uuid-here",
    "chart_type": "pie",  # or "bar", "line", "table"
    "data_category": "departments"  # or "revenue", "expenses"
}
```

### Podcast Tools

#### analyze_budget_for_stories

Analyzes budget documents to find compelling narratives:

```python
{
    "budget_id": "uuid-here",
    "focus_areas": ["Public Safety", "Education"]  # Optional
}
```

#### generate_podcast_script

Generates two-host dialogue script:

```python
{
    "topic": "Budget Priorities",
    "story_data": {...},
    "length_minutes": 10,  # 5, 10, or 15
    "style": "conversational"  # or "educational", "investigative"
}
```

#### generate_audio_with_elevenlabs

Creates audio using ElevenLabs Text-to-Dialogue:

```python
{
    "segments": [
        {"speaker": "Alex", "text": "Welcome to Budget Talk!"},
        {"speaker": "Jordan", "text": "Thanks for having me!"}
    ],
    "voice_settings": {
        "Alex": "9BWtsMINqrJLrRacOk9x",
        "Jordan": "IKne3meq5aSn9XLyUdCD"
    }  # Optional
}
```

#### create_podcast_metadata

Generates chapter markers and transcript:

```python
{
    "title": "Episode Title",
    "description": "Episode description",
    "script_segments": [...],
    "duration_seconds": 600.0
}
```

#### store_podcast

Stores podcast in Supabase:

```python
{
    "budget_id": "uuid-here",
    "title": "Budget Overview 2024",
    "description": "...",
    "audio_data": bytes,
    "metadata": {...}
}
```

## 👥 User Type Personalization

The Budget Analyzer adapts responses based on user type:

- **Citizen**: Focus on practical impact, everyday language, community benefits
- **Student**: Simple explanations, analogies, educational approach
- **Journalist**: Exact numbers, citations, trends, comparison data

## 🔄 Next Steps

- [x] Build Budget Analyzer Agent
- [x] Build Document Processor Agent
- [x] Build Podcast Generator Agent
- [x] Build Chat Orchestrator Agent
- [ ] Set up FastAPI server with AG-UI protocol
- [ ] Integrate with frontend via CopilotKit

## 📚 Documentation

- [Google ADK Documentation](https://ai.google.dev/adk)
- [CopilotKit AG-UI Protocol](https://docs.copilotkit.ai/ag-ui-protocol)
- [Supabase Python Client](https://supabase.com/docs/reference/python/introduction)

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Run tests: `python test_budget_analyzer.py`
4. Submit PR

## 📄 License

MIT
