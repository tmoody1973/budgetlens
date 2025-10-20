

# Building Budget Explorer: A Comprehensive Guide

**A step-by-step guide to building an AI-powered civic budget explorer with Google ADK, Next.js, and Supabase.**

## Introduction

This guide provides a detailed walkthrough for building the Budget Explorer application, an AI-powered platform designed to make civic budgets accessible and understandable for everyone. We will cover the complete development process, from setting up the project to deploying a fully functional application. This guide is intended for developers with some experience in web development, but we will explain each step in detail to make it accessible to beginners.

### What You'll Build

*   **A Next.js frontend** with a chat interface for interacting with AI agents.
*   **A Python backend** using Google ADK to create and manage a multi-agent system.
*   **An admin dashboard** for uploading and processing budget documents.
*   **An AI-powered RAG pipeline** for answering questions about budgets.
*   **Podcast generation** capabilities to create audio data stories.

### Tech Stack

*   **Framework**: Next.js 15.4.6 with React 19
*   **Language**: TypeScript (frontend), Python 3.10+ (backend)
*   **Styling**: Tailwind CSS with shadcn/ui
*   **Agent Framework**: Google Agent Development Kit (ADK)
*   **UI Framework**: CopilotKit with AG-UI
*   **AI Model**: Gemini 2.5 Flash
*   **Database & Storage**: Supabase (PostgreSQL, pgvector, Storage)
*   **Document Processing**: LLMWhisperer
*   **Podcast Generation**: ElevenLabs
*   **Deployment**: Vercel

## Table of Contents

1.  [Project Setup and Configuration](#project-setup-and-configuration)
2.  [Backend: Building the Agentic System with Google ADK](#backend-building-the-agentic-system-with-google-adk)
3.  [Frontend: Building the User Interface with Next.js and CopilotKit](#frontend-building-the-user-interface-with-nextjs-and-copilotkit)
4.  [Integrating the Frontend and Backend with AG-UI](#integrating-the-frontend-and-backend-with-ag-ui)
5.  [Admin Dashboard: Document Upload and Processing](#admin-dashboard-document-upload-and-processing)
6.  [Podcast Generation with ElevenLabs](#podcast-generation-with-elevenlabs)
7.  [Deployment](#deployment)
8.  [Conclusion and Next Steps](#conclusion-and-next-steps)



## 1. Project Setup and Configuration

### 1.1. Environment Setup

First, ensure you have the following installed on your local machine:

*   Node.js (v20.x or later)
*   Python (v3.10 or later)
*   `uv` (Python package manager): `pip install uv`
*   `gh` (GitHub CLI)

### 1.2. Supabase Project

1.  **Create a Supabase project**:
    *   Go to [supabase.com](https://supabase.com/) and create a new project.
    *   Save your project URL and `anon` key.

2.  **Enable pgvector extension**:
    *   In your Supabase project, go to `Database` > `Extensions` and enable `pgvector`.

3.  **Create database tables**:
    *   Go to the `SQL Editor` and run the following SQL to create the necessary tables:

    ```sql
    -- Budgets table to store metadata
    CREATE TABLE budgets (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      file_name TEXT NOT NULL,
      file_url TEXT NOT NULL,
      jurisdiction TEXT,
      year INT,
      budget_type TEXT,
      total_amount BIGINT,
      status TEXT DEFAULT 'pending',
      created_at TIMESTAMPTZ DEFAULT now()
    );

    -- Budget chunks for RAG
    CREATE TABLE budget_chunks (
      id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
      budget_id UUID REFERENCES budgets(id),
      content TEXT NOT NULL,
      page_number INT,
      department TEXT,
      embedding VECTOR(768) -- Adjust vector size based on your model
    );

    -- Function for vector similarity search
    CREATE OR REPLACE FUNCTION match_budget_chunks (
      query_embedding VECTOR(768),
      budget_id_param UUID,
      match_count INT
    )
    RETURNS TABLE (
      id UUID,
      content TEXT,
      similarity FLOAT
    )
    LANGUAGE plpgsql
    AS $$
    BEGIN
      RETURN QUERY
      SELECT
        bc.id,
        bc.content,
        1 - (bc.embedding <=> query_embedding) AS similarity
      FROM budget_chunks AS bc
      WHERE bc.budget_id = budget_id_param
      ORDER BY bc.embedding <=> query_embedding
      LIMIT match_count;
    END;
    $$;
    ```

4.  **Create a storage bucket**:
    *   Go to `Storage` and create a new bucket named `budgets`.

### 1.3. Project Scaffolding

We will use a monorepo structure to manage the frontend and backend in a single repository.

```bash
# Create project directory
mkdir budget-explorer
cd budget-explorer

# Initialize git repository
git init

# Create frontend and backend directories
mkdir frontend backend
```

### 1.4. Backend Setup (Python + Google ADK)

1.  **Create a virtual environment**:

    ```bash
    cd backend
    uv venv
    source .venv/bin/activate
    ```

2.  **Install dependencies**:

    ```bash
    uv pip install google-adk fastapi uvicorn supabase python-dotenv elevenlabs
    ```

3.  **Create `.env` file**:

    ```
    SUPABASE_URL="your-supabase-project-url"
    SUPABASE_KEY="your-supabase-anon-key"
    ELEVENLABS_API_KEY="your-elevenlabs-api-key"
    GEMINI_API_KEY="your-gemini-api-key"
    ```

### 1.5. Frontend Setup (Next.js + CopilotKit)

1.  **Create Next.js app**:

    ```bash
    cd ../frontend
    npx create-next-app@latest . --typescript --tailwind --eslint --app --src-dir --import-alias "@/*"
    ```

2.  **Install dependencies**:

    ```bash
    npm install @copilotkit/react-core @copilotkit/react-ui @supabase/supabase-js
    ```

3.  **Install shadcn/ui**:

    ```bash
    npx shadcn-ui@latest init
    ```

4.  **Create `.env.local` file**:

    ```
    NEXT_PUBLIC_SUPABASE_URL="your-supabase-project-url"
    NEXT_PUBLIC_SUPABASE_ANON_KEY="your-supabase-anon-key"
    GOOGLE_ADK_AGENT_URL="http://localhost:8000" # Your Python backend URL
    ```



## 2. Backend: Building the Agentic System with Google ADK

Our backend is powered by Google ADK, a Python framework for building AI agents. We will use a multi-agent architecture with an orchestrator to route requests to specialized agents.

### 2.1. Agent Architecture

As designed in the architecture phase, we will have:

*   **Chat Orchestrator**: The main entry point that routes requests.
*   **Budget Analyzer**: Analyzes budget documents and answers questions.
*   **Document Processor**: Handles PDF uploads and processing.
*   **Podcast Generator**: Creates audio podcasts from budget data.

### 2.2. Creating the Agents

Create the following directory structure in your `backend` folder:

```
backend/
├── agents/
│   ├── __init__.py
│   ├── chat_orchestrator.py
│   ├── budget_analyzer.py
│   ├── document_processor.py
│   └── podcast_generator.py
├── tools/
│   ├── __init__.py
│   ├── budget_tools.py
│   ├── document_tools.py
│   └── podcast_tools.py
└── main.py
```

### 2.3. Implementing the Tools

First, we'll implement the tools that our agents will use. These tools will interact with Supabase, LLMWhisperer, and ElevenLabs.

**Important**: For detailed LLMWhisperer integration code, see the separate **LLMWhisperer Integration Guide** included in the deliverables.

**`tools/budget_tools.py`**

```python
from google.adk.tools import Tool
from pydantic import BaseModel, Field
import os
from supabase import create_client

# Initialize Supabase client
supabase_client = create_client(
    os.environ.get("SUPABASE_URL"), os.environ.get("SUPABASE_KEY")
)

class SearchBudgetInput(BaseModel):
    query: str = Field(description="Search query for budget documents")
    budget_id: str = Field(description="ID of the budget to search")

async def search_budget_vector_db(query: str, budget_id: str):
    """Search budget documents using vector similarity."""
    # Generate embedding for the query
    import google.generativeai as genai
    genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
    
    result = genai.embed_content(
        model="models/text-embedding-004",
        content=query,
        task_type="retrieval_query"
    )
    embedding = result['embedding']
    
    # Search using Supabase vector similarity
    results = supabase_client.rpc(
        'match_budget_chunks',
        {
            'query_embedding': embedding,
            'budget_id_param': budget_id,
            'match_count': 5
        }
    ).execute()
    
    return {"results": results.data, "query": query}

search_budget_tool = Tool(
    name="search_budget_vector_db",
    description="Search budget documents using semantic similarity",
    input_schema=SearchBudgetInput,
    execute=search_budget_vector_db,
)

# ... (implement other budget tools: get_department_spending, compare_budgets, etc.)
```

**`tools/document_tools.py`**

For document processing with LLMWhisperer, refer to the **LLMWhisperer Integration Guide** for complete implementation. Here's a simplified version:

```python
from google.adk.tools import Tool
from pydantic import BaseModel, Field
from llmwhisperer.client import LLMWhispererClientV2
import os

llm_whisperer = LLMWhispererClientV2({
    'apiKey': os.environ.get('LLMWHISPERER_API_KEY')
})

class ProcessDocumentInput(BaseModel):
    file_path: str = Field(description="Path to the PDF file")
    mode: str = Field(default="form", description="Processing mode")

async def process_with_llmwhisperer(file_path: str, mode: str = "form"):
    """Process PDF with LLMWhisperer."""
    result = await llm_whisperer.whisper({
        'filePath': file_path,
        'mode': mode,
        'output_mode': 'layout_preserving',
        'waitForCompletion': True
    })
    return result

process_document_tool = Tool(
    name="process_with_llmwhisperer",
    description="Process budget PDF documents",
    input_schema=ProcessDocumentInput,
    execute=process_with_llmwhisperer,
)
```

### 2.4. Implementing the Agents

Now, we'll create the agents and provide them with the tools they need.

**`agents/budget_analyzer.py`**

```python
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from tools.budget_tools import search_budget_tool #, ... other tools

budget_analyzer_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="budget_analyzer",
    description="Expert in civic budget analysis and financial explanation",
    instruction="""(Paste instruction from architecture document)""",
    tools=[
        AgentTool(search_budget_tool),
        # ... other tools
    ],
)
```

**(Repeat for `document_processor.py` and `podcast_generator.py`)**

### 2.5. Implementing the Chat Orchestrator

The orchestrator will manage the other agents.

**`agents/chat_orchestrator.py`**

```python
from google.adk.agents import LlmAgent
from .budget_analyzer import budget_analyzer_agent
from .document_processor import document_processor_agent
from .podcast_generator import podcast_generator_agent

chat_orchestrator = LlmAgent(
    model="gemini-2.5-flash",
    name="chat_orchestrator",
    description="Intelligent budget assistant that routes queries to specialized experts",
    instruction="""(Paste instruction from architecture document)""",
    sub_agents=[
        budget_analyzer_agent,
        document_processor_agent,
        podcast_generator_agent,
    ],
)

root_agent = chat_orchestrator
```

### 2.6. Serving the Agents with FastAPI

Finally, we'll create a FastAPI server to expose our agents via the AG-UI protocol.

**`main.py`**

```python
from fastapi import FastAPI
from google.adk.server import create_ag_ui_server
from agents.chat_orchestrator import root_agent

app = FastAPI()

# Create AG-UI server
ag_ui_server = create_ag_ui_server(
    agents={"chat_orchestrator": root_agent}
)

# Mount the AG-UI server
app.mount("/", ag_ui_server)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

To run the backend, execute:

```bash
cd backend
source .venv/bin/activate
uvicorn main:app --reload
```

Your agent backend is now running and ready to accept requests from the frontend.




## 3. Frontend: Building the User Interface with Next.js and CopilotKit

Our frontend is a Next.js application that uses CopilotKit to create an agentic chat interface. CopilotKit handles the communication with our Google ADK backend and provides React hooks and components for building the UI.

### 3.1. Directory Structure

Organize your `frontend/src` directory as follows:

```
frontend/src/
├── app/
│   ├── api/
│   │   └── copilotkit/
│   │       └── route.ts
│   ├── layout.tsx
│   └── page.tsx
├── components/
│   ├── budget-selector.tsx
│   └── visualization-panel.tsx
└── lib/
    └── supabase.ts
```

### 3.2. Setting up CopilotKit

First, we need to wrap our application in the `CopilotKit` provider. This will provide the context for all CopilotKit components and hooks.

**`src/app/layout.tsx`**

```tsx
import { CopilotKit } from "@copilotkit/react-core";
import "@copilotkit/react-ui/styles.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <CopilotKit 
          runtimeUrl="/api/copilotkit" // The API route we'll create next
          agent="chat_orchestrator" // The name of our root agent
        >
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}
```

### 3.3. Creating the CopilotKit API Route

This API route will be the bridge between our Next.js frontend and the Python backend. It uses CopilotKit's `AgentRuntime` to connect to the AG-UI server we created.

**`src/app/api/copilotkit/route.ts`**

```typescript
import { CopilotRuntime, AgentRuntime } from "@copilotkit/runtime";

export async function POST(req: Request) {
  const copilotKit = new CopilotRuntime();
  
  // Connect to your Python Google ADK backend
  const agentRuntime = new AgentRuntime({
    url: process.env.GOOGLE_ADK_AGENT_URL!,
    protocol: "ag-ui"
  });

  return copilotKit.response(req, agentRuntime);
}
```

### 3.4. Building the Main Page

The main page will contain the chat interface and our custom components.

**`src/app/page.tsx`**

```tsx
import { CopilotChat } from "@copilotkit/react-ui";
import BudgetSelector from "@/components/budget-selector";
import VisualizationPanel from "@/components/visualization-panel";

export default function Home() {
  return (
    <div className="flex h-screen">
      <div className="w-1/4 p-4">
        <BudgetSelector />
      </div>
      <div className="w-1/2">
        <CopilotChat 
          labels={{
            title: "Budget Explorer Assistant",
            initial: "Ask me anything about civic budgets!"
          }}
        />
      </div>
      <div className="w-1/4 p-4">
        <VisualizationPanel />
      </div>
    </div>
  );
}
```

### 3.5. Implementing Custom Components

**`components/budget-selector.tsx`**

This component will allow users to select which budget to analyze.

```tsx
"use client";

import { useCopilotState } from "@copilotkit/react-core";
import { useEffect, useState } from "react";
import { createClient } from "@/lib/supabase";

export default function BudgetSelector() {
  const [budgets, setBudgets] = useState<any[]>([]);
  const { setCopilotState } = useCopilotState();

  useEffect(() => {
    const fetchBudgets = async () => {
      const supabase = createClient();
      const { data } = await supabase.from("budgets").select();
      setBudgets(data || []);
    };
    fetchBudgets();
  }, []);

  const handleSelectBudget = (budgetId: string) => {
    setCopilotState({ selected_budget_id: budgetId });
  };

  return (
    <div>
      <h2 className="text-lg font-bold">Select a Budget</h2>
      <ul>
        {budgets.map((budget) => (
          <li key={budget.id}>
            <button onClick={() => handleSelectBudget(budget.id)}>
              {budget.jurisdiction} {budget.year}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
```

**`components/visualization-panel.tsx`**

This component will render charts and other visualizations generated by the agent.

```tsx
"use client";

import { useCopilotState } from "@copilotkit/react-core";

export default function VisualizationPanel() {
  const { copilotState } = useCopilotState();

  return (
    <div>
      <h2 className="text-lg font-bold">Visualizations</h2>
      {copilotState.chartData && (
        <div>
          {/* Render chart using a library like Recharts or Chart.js */}
          <p>Chart data received:</p>
          <pre>{JSON.stringify(copilotState.chartData, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}
```

With these components, you have a basic frontend that can interact with your agents. The `BudgetSelector` uses `setCopilotState` to share the selected budget with the backend agents, and the `VisualizationPanel` displays data sent from the agents.


## 4. Integrating the Frontend and Backend with AG-UI

The magic that connects our Next.js frontend and Python backend is the **AG-UI (Agent-User Interaction) protocol**. CopilotKit and Google ADK both support this protocol, making the integration seamless.

### 4.1. How it Works

1.  **Frontend Request**: When you type a message in the `CopilotChat` component, CopilotKit sends an AG-UI event to the API route `/api/copilotkit`.

2.  **API Route Bridge**: The Next.js API route receives the request and, using `AgentRuntime`, forwards it to your Python backend at the URL specified in `GOOGLE_ADK_AGENT_URL`.

3.  **Backend Processing**: The `ag_ui_server` in your Python backend receives the request and passes it to the `chat_orchestrator` agent.

4.  **Agent Execution**: The orchestrator and its sub-agents process the request, call tools, and generate a response.

5.  **Streaming Response**: The response is streamed back to the frontend through the same AG-UI protocol. CopilotKit receives the streaming events and updates the UI in real-time.

### 4.2. Shared State

CopilotKit's `useCopilotState` hook allows you to share state between the frontend and backend agents. In our `BudgetSelector` component, we used `setCopilotState({ selected_budget_id: budgetId })`. This makes the `selected_budget_id` available in the session state for all agents on the backend, so they know which budget to analyze.

## 5. Admin Dashboard: Document Upload and Processing

We'll create a simple admin page for uploading budget PDFs.

1.  **Create an admin page** at `frontend/src/app/admin/page.tsx`.
2.  **Build a file upload component** that uses the Supabase client to upload the file to your `budgets` storage bucket.
3.  **Trigger the document processor agent** after a successful upload.

**`src/app/admin/page.tsx`**

```tsx
"use client";

import { useState } from "react";
import { createClient } from "@/lib/supabase";
import { useCopilotAction } from "@copilotkit/react-core";

export default function AdminPage() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  const documentProcessorAction = useCopilotAction({
    name: "processDocument",
    description: "Trigger the document processing agent for a new budget PDF.",
    parameters: [
      {
        name: "fileName",
        type: "string",
        description: "The name of the file to process.",
      },
    ],
    handler: async ({ fileName }) => {
      // This function is called from the frontend to trigger the backend agent.
      // The actual processing happens in the Python agent.
      alert(`Processing document: ${fileName}`);
    },
  });

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);

    const supabase = createClient();
    const { data, error } = await supabase.storage
      .from("budgets")
      .upload(file.name, file);

    if (error) {
      alert("Error uploading file: " + error.message);
    } else {
      // After upload, trigger the document processor agent
      await documentProcessorAction.run({ fileName: file.name });
      alert("File uploaded and processing started!");
    }
    setUploading(false);
  };

  return (
    <div>
      <h1>Admin Dashboard</h1>
      <input type="file" onChange={handleFileChange} />
      <button onClick={handleUpload} disabled={uploading}>
        {uploading ? "Uploading..." : "Upload Budget PDF"}
      </button>
    </div>
  );
}
```

## 6. Podcast Generation with ElevenLabs

To generate podcasts, we'll create a button that triggers the `podcast_generator_agent`.

1.  **Add a "Generate Podcast" button** to the `VisualizationPanel`.
2.  **Use `useCopilotAction`** to define a frontend action that calls the backend agent.

**`components/visualization-panel.tsx` (updated)**

```tsx
"use client";

import { useCopilotState, useCopilotAction } from "@copilotkit/react-core";

export default function VisualizationPanel() {
  const { copilotState } = useCopilotState();

  const podcastGeneratorAction = useCopilotAction({
    name: "generatePodcast",
    description: "Trigger the podcast generation agent.",
    handler: async () => {
      alert("Generating podcast... This may take a few minutes.");
    },
  });

  return (
    <div>
      <h2 className="text-lg font-bold">Visualizations & Actions</h2>
      {copilotState.chartData && (
        <div>
          {/* Render chart */}
        </div>
      )}
      <button onClick={() => podcastGeneratorAction.run({})}>Generate Podcast</button>
      {copilotState.podcastUrl && (
        <audio controls src={copilotState.podcastUrl} />
      )}
    </div>
  );
}
```

The `podcast_generator_agent` in your Python backend will perform the actual work of generating the script and audio, and then it can use `setCopilotState` to send the final audio URL back to the frontend.

## 7. Deployment

### 7.1. Deploying the Frontend (Vercel)

1.  Push your monorepo to a GitHub repository.
2.  Go to [vercel.com](https://vercel.com/) and create a new project.
3.  Connect your GitHub repository.
4.  Set the **Root Directory** to `frontend`.
5.  Add your environment variables (`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY`, `GOOGLE_ADK_AGENT_URL`).
6.  Click **Deploy**.

### 7.2. Deploying the Backend (Render)

1.  Go to [render.com](https://render.com/) and create a new **Web Service**.
2.  Connect your GitHub repository.
3.  Set the **Root Directory** to `backend`.
4.  Set the **Build Command** to `uv pip install -r requirements.txt` (you will need to create a `requirements.txt` file from your virtual environment).
5.  Set the **Start Command** to `uvicorn main:app --host 0.0.0.0 --port $PORT`.
6.  Add your environment variables (`SUPABASE_URL`, `SUPABASE_KEY`, `ELEVENLABS_API_KEY`, `GEMINI_API_KEY`).
7.  Click **Create Web Service**.
8.  Once deployed, update the `GOOGLE_ADK_AGENT_URL` environment variable in your Vercel project to the URL of your deployed backend.

## 8. Conclusion and Next Steps

You have now built a powerful, AI-powered Budget Explorer application. This guide has walked you through setting up a multi-agent system with Google ADK, building a user interface with Next.js and CopilotKit, and deploying the entire stack.

### Next Steps

*   **Improve the UI**: Add more visualizations, user authentication, and a more polished design.
*   **Enhance the Agents**: Add more tools and capabilities to your agents, such as sending emails or creating reports.
*   **Expand the Data Sources**: Integrate more external APIs to provide even richer context.
*   **Add More User Types**: Create specialized experiences for auditors, city council members, or other personas.

This project provides a solid foundation for building sophisticated agentic applications. The combination of Google ADK for agent orchestration and CopilotKit for UI integration is a powerful stack for creating AI-native products.

