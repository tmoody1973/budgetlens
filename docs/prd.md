# Budget Explorer - Product Requirements Document (PRD)

**Version:** 1.0  
**Date:** October 19, 2025  
**Author:** Product Team  
**Status:** Ready for Development

---

## Executive Summary

Budget Explorer is an AI-powered civic budget analysis platform that makes government budgets accessible and understandable for citizens, students, and journalists. The application uses a multi-agent architecture powered by Google ADK to provide intelligent budget analysis, generate podcasts, and create visualizations.

**Key Innovation:** Admin-controlled document processing ensures cost control while providing high-quality RAG-powered budget analysis to all users.

---

## 1. Product Vision

### Mission Statement
Democratize access to civic budget information by transforming complex government documents into accessible, conversational insights.

### Target Users

1. **Citizens** (Primary)
   - Want to understand how their tax dollars are spent
   - Need plain-language explanations
   - Interested in community impact

2. **Students** (Secondary)
   - Learning about civic budgets and government finance
   - Need educational, discovery-based approach
   - Benefit from Socratic questioning

3. **Journalists** (Secondary)
   - Investigating budget stories
   - Need comparative analysis and anomaly detection
   - Require citation and export capabilities

4. **Admins** (Internal)
   - Government staff or platform administrators
   - Upload and process budget documents
   - Manage document quality and availability

### Success Metrics

- **User Engagement:** 70% of users ask 3+ questions per session
- **Document Coverage:** 50+ civic budgets available within 6 months
- **User Satisfaction:** 4.5+ star rating
- **Podcast Generation:** 500+ podcasts generated per month
- **Processing Efficiency:** Documents processed within 10 minutes

---

## 2. Core Features

### 2.1 User Features (Public)

#### Feature: Budget Selection
**Priority:** P0 (Must Have)

**Description:** Users can browse and select from available civic budgets.

**Requirements:**
- Display list of available budgets with metadata (jurisdiction, year, type)
- Filter by jurisdiction, year, budget type
- Search functionality
- Show budget status (available, processing)
- Display key stats (total amount, departments, pages)

**User Stories:**
- As a citizen, I want to select my local budget so I can learn about my community's spending
- As a student, I want to compare budgets from different cities for my research
- As a journalist, I want to quickly find specific budget documents

#### Feature: AI-Powered Chat Interface
**Priority:** P0 (Must Have)

**Description:** Conversational interface for asking questions about budgets.

**Requirements:**
- Real-time streaming responses
- Suggested questions based on user type
- Conversation history
- Context awareness (remembers previous questions)
- Source citations for all information
- Ability to ask follow-up questions
- Support for complex queries (comparisons, trends, calculations)

**User Stories:**
- As a citizen, I want to ask "How much is spent on parks?" and get a clear answer
- As a student, I want the AI to guide my learning with questions
- As a journalist, I want to ask complex comparative questions

#### Feature: Dynamic Visualizations
**Priority:** P0 (Must Have)

**Description:** Auto-generated charts and graphs based on budget data.

**Requirements:**
- Bar charts, line charts, pie charts, tables
- Interactive (hover for details, click to filter)
- Export capabilities (PNG, CSV, PDF)
- Responsive design
- Accessible (screen reader compatible)
- Auto-generated based on agent responses

**User Stories:**
- As a citizen, I want to see visual representations of spending
- As a journalist, I want to export charts for my articles
- As a student, I want to explore data interactively

#### Feature: Podcast Generation
**Priority:** P1 (Should Have)

**Description:** Generate audio podcasts that explain budget data stories.

**Requirements:**
- Topic selection (full overview, department focus, custom topic)
- Length options (5, 10, 15 minutes)
- Two-host conversational format
- Voice customization options
- Chapter markers and timestamps
- Transcript view
- Download MP3
- Share functionality

**User Stories:**
- As a citizen, I want to listen to budget explanations while commuting
- As a student, I want to learn about budgets in an engaging audio format
- As a journalist, I want to share budget stories as podcasts

#### Feature: User Type Personalization
**Priority:** P1 (Should Have)

**Description:** Tailored experience based on user type.

**Requirements:**
- User type selection on first visit
- Citizen mode: Practical, community-focused responses
- Student mode: Educational, Socratic questioning approach
- Journalist mode: Investigative insights, story angles, citations
- Ability to switch user type
- Persistent preference

**User Stories:**
- As a student, I want responses that help me learn, not just provide answers
- As a journalist, I want to see potential story angles highlighted
- As a citizen, I want explanations focused on community impact

### 2.2 Admin Features (Authenticated)

#### Feature: Admin Authentication
**Priority:** P0 (Must Have)

**Description:** Secure login for administrators.

**Requirements:**
- Email/password authentication via Supabase Auth
- Role-based access control (admin role required)
- Session management
- Secure password reset
- Optional: Multi-factor authentication

**User Stories:**
- As an admin, I want to securely log in to upload documents
- As a platform owner, I want to ensure only authorized users can process documents

#### Feature: Document Upload
**Priority:** P0 (Must Have)

**Description:** Upload budget PDF documents for processing.

**Requirements:**
- Drag-and-drop file upload
- File validation (PDF only, max 50MB)
- Metadata form (jurisdiction, year, type, total amount)
- Preview uploaded file
- Batch upload support (future)

**User Stories:**
- As an admin, I want to upload budget PDFs easily
- As an admin, I want to provide metadata to help users find documents

#### Feature: Document Processing Pipeline
**Priority:** P0 (Must Have)

**Description:** Automated processing of budget documents using LLMWhisperer and RAG.

**Requirements:**
- Upload to Supabase Storage
- Process with LLMWhisperer API (via Document Processor Agent)
- Extract metadata automatically
- Chunk documents intelligently
- Generate embeddings with Gemini
- Store in Supabase pgvector
- Real-time progress updates
- Error handling and retry mechanism
- Processing mode selection (form, table, high_quality, native_text)

**Technical Flow:**
1. Admin uploads PDF
2. File stored in Supabase Storage
3. Document Processor Agent triggered
4. Agent calls LLMWhisperer tool to extract text
5. Agent chunks text by departments/sections
6. Agent generates embeddings using Gemini
7. Agent stores chunks + embeddings in Supabase
8. Budget marked as "available" for users

**User Stories:**
- As an admin, I want documents processed automatically without manual intervention
- As an admin, I want to see real-time progress of document processing
- As an admin, I want to retry processing if it fails

#### Feature: Document Management
**Priority:** P1 (Should Have)

**Description:** Manage existing budget documents.

**Requirements:**
- List all uploaded budgets
- View processing status
- Edit metadata
- Reprocess with different mode
- Delete documents
- Archive old budgets
- View usage statistics per budget

**User Stories:**
- As an admin, I want to update metadata if I made a mistake
- As an admin, I want to reprocess a document if quality is poor
- As an admin, I want to see which budgets are most popular

#### Feature: Admin Dashboard
**Priority:** P1 (Should Have)

**Description:** Overview of system status and usage.

**Requirements:**
- Total budgets count
- Processing queue status
- Active users count
- Total queries count
- Recent uploads
- Processing errors
- Storage usage

**User Stories:**
- As an admin, I want to see system health at a glance
- As a platform owner, I want to monitor usage and costs

---

## 3. Technical Architecture

### 3.1 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Next.js)                    │
│  ┌───────────────────────────────────────────────────┐  │
│  │         CopilotKit (UI Layer)                     │  │
│  │  - Agentic Chat UI                                │  │
│  │  - Generative UI Components                       │  │
│  │  - Frontend/Backend Actions                       │  │
│  │  - Shared State Management                        │  │
│  └───────────────────────────────────────────────────┘  │
│                          │                               │
│                          │ AG-UI Protocol                │
│                          ▼                               │
└─────────────────────────────────────────────────────────┘
                          │
                          │ HTTP/WebSocket
                          ▼
┌─────────────────────────────────────────────────────────┐
│              Backend (Python + Google ADK)               │
│  ┌───────────────────────────────────────────────────┐  │
│  │         Google ADK Agents                         │  │
│  │  - Chat Orchestrator (routes requests)            │  │
│  │  - Budget Analyzer (answers questions)            │  │
│  │  - Document Processor (processes PDFs)            │  │
│  │  - Podcast Generator (creates audio)              │  │
│  └───────────────────────────────────────────────────┘  │
│                          │                               │
│                          │ Tools                         │
│                          ▼                               │
│  ┌───────────────────────────────────────────────────┐  │
│  │         External Services                         │  │
│  │  - Supabase (DB, Storage, Vector DB, Auth)        │  │
│  │  - LLMWhisperer (Document Processing)             │  │
│  │  - ElevenLabs (Podcast Generation)                │  │
│  │  - Gemini 2.5 Flash (LLM & Embeddings)            │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 3.2 Agent Architecture

#### Chat Orchestrator Agent
- **Role:** Routes user queries to appropriate specialized agents
- **Sub-agents:** Budget Analyzer, Document Processor, Podcast Generator
- **Tools:** None (delegates to sub-agents)

#### Budget Analyzer Agent
- **Role:** Answers questions about budgets
- **Tools:**
  - `search_budget_vector_db` - RAG search through budget documents
  - `get_department_spending` - Retrieve specific department data
  - `compare_budgets` - Compare across years or jurisdictions
  - `get_census_data` - Demographic context (optional)
  - `explain_budget_term` - Simplify complex terminology
  - `generate_chart_data` - Prepare visualization data

#### Document Processor Agent
- **Role:** Processes uploaded budget PDFs (admin only)
- **Tools:**
  - `upload_to_supabase_storage` - Store PDF
  - `process_with_llmwhisperer` - Extract text (LLMWhisperer API)
  - `extract_budget_metadata` - Identify key attributes
  - `chunk_document` - Split into semantic chunks
  - `generate_embeddings` - Create vectors with Gemini
  - `store_in_vector_db` - Save to Supabase pgvector
  - `update_processing_status` - Real-time progress

#### Podcast Generator Agent
- **Role:** Creates audio podcasts about budgets
- **Tools:**
  - `analyze_budget_for_stories` - Find compelling narratives
  - `generate_podcast_script` - Create dialogue
  - `generate_audio_with_elevenlabs` - Convert to audio
  - `create_podcast_metadata` - Generate title, chapters
  - `store_podcast` - Save to Supabase Storage

### 3.3 Data Models

#### Budgets Table
```sql
CREATE TABLE budgets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  file_name TEXT NOT NULL,
  file_url TEXT NOT NULL,
  jurisdiction TEXT NOT NULL,
  year INT NOT NULL,
  budget_type TEXT NOT NULL, -- 'operating', 'capital', 'proposed', 'approved'
  total_amount BIGINT,
  department_count INT,
  page_count INT,
  status TEXT DEFAULT 'pending', -- 'pending', 'processing', 'ready', 'error'
  processing_mode TEXT, -- 'form', 'table', 'high_quality', 'native_text'
  error_message TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  created_by UUID REFERENCES auth.users(id)
);
```

#### Budget Chunks Table
```sql
CREATE TABLE budget_chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID REFERENCES budgets(id) ON DELETE CASCADE,
  content TEXT NOT NULL,
  page_number INT,
  department TEXT,
  category TEXT,
  embedding VECTOR(768), -- Gemini embedding dimension
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Index for vector similarity search
CREATE INDEX ON budget_chunks USING ivfflat (embedding vector_cosine_ops);
```

#### Podcasts Table
```sql
CREATE TABLE podcasts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  budget_id UUID REFERENCES budgets(id),
  title TEXT NOT NULL,
  description TEXT,
  topic TEXT,
  duration INT, -- seconds
  audio_url TEXT NOT NULL,
  transcript TEXT,
  chapters JSONB, -- [{time: 0, title: "Introduction"}, ...]
  created_at TIMESTAMPTZ DEFAULT now(),
  created_by UUID REFERENCES auth.users(id)
);
```

#### User Preferences Table
```sql
CREATE TABLE user_preferences (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES auth.users(id),
  user_type TEXT, -- 'citizen', 'student', 'journalist'
  preferences JSONB,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);
```

### 3.4 Technology Stack

**Frontend:**
- Next.js 15.4.6 (App Router)
- React 19
- TypeScript
- Tailwind CSS
- shadcn/ui components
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

**Deployment:**
- Vercel (Frontend)
- Render/Railway (Backend)
- Supabase Cloud (Database)

---

## 4. User Flows

### 4.1 Citizen User Flow

1. User visits Budget Explorer
2. Selects "Citizen" user type
3. Browses available budgets
4. Selects local budget (e.g., Milwaukee County 2026)
5. Sees suggested questions
6. Asks "How much is spent on parks?"
7. Chat Orchestrator routes to Budget Analyzer
8. Budget Analyzer:
   - Searches vector DB for parks spending
   - Finds relevant chunks
   - Generates plain-language response
   - Creates bar chart showing spending over time
9. User sees response with chart
10. Asks follow-up: "Why did it increase?"
11. Agent provides context with demographic data
12. User satisfied, ends session

### 4.2 Admin Document Upload Flow

1. Admin logs in with credentials
2. Navigates to Admin Dashboard
3. Clicks "Upload New Budget"
4. Drags PDF file into upload area
5. Fills metadata form:
   - Jurisdiction: Milwaukee County
   - Year: 2026
   - Type: Operating
   - Total Amount: $1,200,000,000
6. Clicks "Upload & Process"
7. File uploads to Supabase Storage
8. Document Processor Agent triggered
9. Agent calls `process_with_llmwhisperer` tool:
   - Sends PDF to LLMWhisperer API
   - Waits for processing (shows progress)
   - Receives layout-preserving text
10. Agent chunks document by departments
11. Agent generates embeddings with Gemini
12. Agent stores chunks in pgvector
13. Budget status updated to "ready"
14. Admin sees success message
15. Admin tests with sample query
16. Budget now available to all users

### 4.3 Podcast Generation Flow

1. User asks "Generate a podcast about this budget"
2. Chat Orchestrator routes to Podcast Generator
3. Podcast Generator Agent:
   - Analyzes budget for compelling stories
   - Creates outline (opening, findings, context, takeaways)
   - Shows outline to user
4. User approves outline
5. Agent generates two-host dialogue script
6. Agent calls `generate_audio_with_elevenlabs` tool
7. ElevenLabs creates audio (shows progress)
8. Agent stores podcast in Supabase
9. Podcast player appears with audio
10. User listens, downloads, or shares

---

## 5. Security & Privacy

### Authentication
- Supabase Auth for admin login
- Row-level security (RLS) policies
- Only admins can upload/process documents
- Public read access to processed budgets

### Data Protection
- API keys stored in environment variables
- HTTPS only
- No PII collected from public users
- Admin actions logged for audit

### Cost Control
- Only admins can trigger LLMWhisperer processing
- Rate limiting on API endpoints
- Document size limits (50MB max)
- Processing queue to prevent overload

---

## 6. Performance Requirements

- **Page Load:** < 2 seconds
- **Chat Response:** < 3 seconds for first token
- **Document Processing:** < 10 minutes for 1000-page PDF
- **Podcast Generation:** < 2 minutes for 10-minute podcast
- **Concurrent Users:** Support 1000+ simultaneous users
- **Database Queries:** < 500ms for vector search

---

## 7. Accessibility Requirements

- WCAG 2.1 AA compliance
- Keyboard navigation support
- Screen reader compatibility
- High contrast mode
- Text scaling support (up to 200%)
- Captions for podcasts (transcripts)

---

## 8. Future Enhancements (Post-MVP)

### Phase 2
- Budget comparison tool (compare multiple jurisdictions)
- Email alerts for budget updates
- Saved queries and bookmarks
- Budget change notifications
- Multi-language support

### Phase 3
- Mobile apps (iOS, Android)
- API for third-party integrations
- Bulk document upload
- Advanced analytics dashboard
- Custom report generation

### Phase 4
- Collaborative features (annotations, comments)
- Integration with government data APIs
- Predictive budget analysis
- Community forums

---

## 9. Success Criteria

### Launch Criteria (MVP)
- ✅ 10+ budgets processed and available
- ✅ All core features functional
- ✅ Admin dashboard operational
- ✅ Security audit passed
- ✅ Performance benchmarks met
- ✅ User testing completed (5+ users per type)

### 3-Month Goals
- 50+ budgets available
- 1000+ active users
- 500+ podcasts generated
- 4.5+ star rating
- < 5% error rate in document processing

### 6-Month Goals
- 100+ budgets available
- 5000+ active users
- Partnership with 10+ municipalities
- Featured in civic tech publications
- Revenue model validated (if applicable)

---

## 10. Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| LLMWhisperer API costs exceed budget | High | Medium | Implement strict admin-only access, document size limits, processing queue |
| Poor document processing quality | High | Medium | Support multiple processing modes, manual retry with different modes, quality testing |
| Low user adoption | High | Low | User testing, marketing campaign, partnerships with civic organizations |
| Agent hallucinations | Medium | Medium | Strict RAG-only responses, source citations, confidence scores |
| Slow response times | Medium | Low | Caching, optimized vector search, CDN for static assets |
| Security breach | High | Low | Regular security audits, RLS policies, API key rotation |

---

## 11. Open Questions

1. **Monetization:** Free for citizens, paid for municipalities?
2. **Branding:** Budget Explorer or different name?
3. **Partnerships:** Which municipalities to target first?
4. **Moderation:** How to handle inappropriate questions?
5. **Scalability:** When to move to dedicated infrastructure?

---

## Appendix A: Glossary

- **RAG:** Retrieval-Augmented Generation - AI technique that retrieves relevant documents before generating responses
- **Vector DB:** Database optimized for similarity search using embeddings
- **Embedding:** Numerical representation of text that captures semantic meaning
- **Agent:** AI system that can use tools and make decisions
- **Tool:** Function that an agent can call to perform actions
- **AG-UI:** Agent-User Interaction protocol for connecting agents to UIs
- **LLMWhisperer:** Service that converts PDFs to LLM-ready text format

---

## Appendix B: References

- Google ADK Documentation: https://developers.google.com/adk
- CopilotKit Documentation: https://docs.copilotkit.ai
- LLMWhisperer API: https://docs.unstract.com/llmwhisperer
- Supabase Documentation: https://supabase.com/docs
- ElevenLabs API: https://elevenlabs.io/docs

---

**Document Status:** Ready for Development  
**Next Steps:** Create implementation guide for Claude Code

