# Understanding How the Agentic System Works: A Beginner's Guide

## What is an Agentic System?

An **agentic system** is an AI architecture where multiple specialized AI agents work together to accomplish complex tasks. Think of it like a team of experts, where each person has a specific role and they collaborate to solve problems.

In the Budget Explorer app, we have **four main agents**:

1.  **Chat Orchestrator** - The team manager who decides which expert to consult
2.  **Budget Analyzer** - The financial expert who answers budget questions
3.  **Document Processor** - The librarian who organizes and processes documents
4.  **Podcast Generator** - The storyteller who creates audio narratives

## How Do Agents Work?

### The Basic Agent Loop

An agent follows a simple loop:

```
1. Receive a task or question
2. Think about what to do
3. Use tools to gather information or perform actions
4. Generate a response
5. Repeat if needed
```

For example, when you ask "How much does Milwaukee spend on parks?", the Budget Analyzer agent:

1.  **Receives** your question
2.  **Thinks** "I need to search the budget document for parks spending"
3.  **Uses the tool** `search_budget_vector_db` to find relevant sections
4.  **Reads** the results from the tool
5.  **Thinks** "I should also compare this to previous years"
6.  **Uses another tool** `compare_budgets` to get historical data
7.  **Generates** a comprehensive answer with context

This is called **multi-step reasoning** - the agent can call multiple tools in sequence to build up a complete answer.

## The Orchestrator Pattern

The **Chat Orchestrator** is the "brain" of the system. It's like a receptionist who directs you to the right department.

### How It Works

```
User asks a question
    ↓
Chat Orchestrator analyzes the question
    ↓
Orchestrator decides which agent to delegate to
    ↓
Specialized agent handles the task
    ↓
Result goes back to the user
```

### Example Flow

**User**: "Upload this budget PDF and then tell me about education spending"

**Chat Orchestrator thinks**: "This has two parts:
1.  Upload request → needs Document Processor
2.  Education spending question → needs Budget Analyzer"

**Step 1**: Orchestrator delegates to **Document Processor Agent**
- Document Processor uploads the file
- Processes it with LLMWhisperer
- Stores it in the database
- Reports back: "Document processed successfully"

**Step 2**: Orchestrator delegates to **Budget Analyzer Agent**
- Budget Analyzer searches the newly processed document
- Finds education spending information
- Generates a detailed explanation
- Reports back with the answer

**Chat Orchestrator** combines both responses and sends to user:
"I've processed your budget document. Regarding education spending, Milwaukee County allocated $X million..."

## Tools: How Agents Interact with the World

Agents can't directly access databases or APIs. Instead, they use **tools** - functions that perform specific actions.

### Example: The Search Tool

```python
# This is a tool definition
search_budget_tool = Tool(
    name="search_budget_vector_db",
    description="Search budget documents using semantic similarity",
    execute=search_function  # The actual function that does the work
)
```

When an agent wants to search:

1.  Agent decides: "I need to search for 'parks spending'"
2.  Agent calls the tool: `search_budget_vector_db(query="parks spending")`
3.  The tool function runs and searches the database
4.  The tool returns results to the agent
5.  Agent reads the results and decides what to do next

### Why Use Tools?

-   **Separation of concerns**: Agents focus on reasoning, tools handle actions
-   **Reusability**: Multiple agents can use the same tools
-   **Safety**: Tools can validate inputs and handle errors
-   **Extensibility**: Easy to add new capabilities by adding new tools

## Communication Between Frontend and Backend

### The AG-UI Protocol

The **AG-UI (Agent-User Interaction) protocol** is like a common language that allows the frontend (Next.js) and backend (Python agents) to talk to each other, even though they're written in different programming languages.

### The Flow

```
User types message in chat
    ↓
CopilotKit (frontend) sends message via AG-UI protocol
    ↓
Next.js API route receives it
    ↓
API route forwards to Python backend
    ↓
Google ADK agents process the message
    ↓
Agents stream response back via AG-UI protocol
    ↓
CopilotKit receives streaming response
    ↓
UI updates in real-time as response comes in
```

### Why This Architecture?

-   **Best tool for the job**: Python is great for AI/ML, TypeScript is great for web UIs
-   **Separation**: Frontend and backend can be developed independently
-   **Scalability**: Backend can handle multiple frontend clients
-   **Flexibility**: Easy to swap out components (e.g., use a different UI framework)

## State Management: How Agents Remember Context

### Session State

When you're having a conversation with the Budget Explorer, the system needs to remember:

-   Which budget you're analyzing
-   What you've already asked about
-   Your user type (student, journalist, citizen)
-   Previous answers and context

This is stored in **session state**, which is shared between the frontend and all agents.

### Example

```
User selects "Milwaukee 2026 Budget" from dropdown
    ↓
Frontend updates state: { selected_budget_id: "milwaukee_2026" }
    ↓
State is sent to backend with every message
    ↓
All agents can see: "User is asking about Milwaukee 2026 Budget"
    ↓
Agents use this context to provide relevant answers
```

## The RAG Pipeline: How Agents "Read" Documents

**RAG (Retrieval-Augmented Generation)** is how agents access information from budget documents.

### The Process

1.  **Document Upload**: Admin uploads a PDF
2.  **Processing**: LLMWhisperer converts PDF to text
3.  **Chunking**: Text is split into smaller pieces (chunks)
4.  **Embedding**: Each chunk is converted to a vector (a list of numbers that represents the meaning)
5.  **Storage**: Vectors are stored in Supabase's pgvector database

### When You Ask a Question

1.  Your question is converted to a vector
2.  The system finds chunks with similar vectors (similar meaning)
3.  Those chunks are given to the agent as context
4.  The agent reads the chunks and generates an answer

### Why This Works

-   **Semantic search**: Finds relevant information even if exact words don't match
-   **Scalable**: Can handle huge documents (1000+ pages)
-   **Fast**: Vector search is very efficient
-   **Contextual**: Agent gets relevant excerpts, not the entire document

## Loop Control: Preventing Infinite Loops

Agents can call tools multiple times, but we need to prevent them from running forever.

### The Solution: Step Limits

```python
budget_analyzer_agent = LlmAgent(
    # ... other config ...
    stopWhen=stepCountIs(20)  # Maximum 20 steps
)
```

**What's a step?**
-   Each time the agent generates text OR calls a tool = 1 step

**Example sequence**:
1.  Step 1: Agent calls `search_budget_vector_db` tool
2.  Step 2: Agent calls `get_census_data` tool
3.  Step 3: Agent calls `compare_budgets` tool
4.  Step 4: Agent generates final text response → **DONE**

The agent stopped at step 4 because it generated text (not a tool call), which signals completion.

If the agent reaches step 20 without generating text, it's forced to stop and return what it has so far.

## Error Handling: What If Something Goes Wrong?

Agents are instructed to handle errors gracefully:

```python
instruction="""
...
ERROR HANDLING:
- If a tool fails, explain the error to the user and try an alternative
- If you don't have enough information, ask clarifying questions
- If a budget document isn't available, suggest uploading it
"""
```

### Example

**User**: "Tell me about the 2030 budget"

**Agent thinks**: "I need to search for the 2030 budget"

**Agent calls**: `search_budget_vector_db(budget_id="2030")`

**Tool returns**: ERROR: Budget not found

**Agent responds**: "I don't have the 2030 budget in my database yet. Would you like to upload it? Or I can tell you about the 2026 budget instead."

## Putting It All Together: A Complete Example

Let's trace a complete interaction:

**User**: "Why does Milwaukee spend so much on the Sheriff's department?"

1.  **Frontend**: CopilotKit sends message to `/api/copilotkit`
2.  **API Route**: Forwards to Python backend via AG-UI
3.  **Chat Orchestrator**: Receives message, analyzes intent
    -   Thinks: "This is a budget analysis question"
    -   Delegates to **Budget Analyzer Agent**
4.  **Budget Analyzer Agent**: Starts processing
    -   **Step 1**: Calls `search_budget_vector_db("Sheriff department spending")`
    -   Receives: "Sheriff budget is $180M, includes corrections, patrols, court security..."
    -   **Step 2**: Calls `get_census_data("Milwaukee", "crime_rates")`
    -   Receives: "Crime rate 23% above state average..."
    -   **Step 3**: Calls `compare_budgets("Sheriff", "peer_counties")`
    -   Receives: "Milwaukee Sheriff budget is 15% higher than similar counties..."
    -   **Step 4**: Generates response (streaming back to frontend)
5.  **Frontend**: CopilotKit receives streaming response and displays it in real-time
6.  **User**: Sees the answer appear word by word

**Final Response**: "Milwaukee County's Sheriff's department budget of $180M is higher than similar counties due to several factors: [detailed explanation with context from all three tools]"

## Key Takeaways for Beginners

1.  **Agents are specialized**: Each agent has a specific role and expertise
2.  **Orchestrator coordinates**: The Chat Orchestrator routes requests to the right agent
3.  **Tools extend capabilities**: Agents use tools to access data and perform actions
4.  **Multi-step reasoning**: Agents can call multiple tools in sequence to build comprehensive answers
5.  **AG-UI connects everything**: The protocol allows frontend and backend to communicate seamlessly
6.  **State provides context**: Session state helps agents remember what you're talking about
7.  **RAG enables document understanding**: Vector search lets agents find relevant information in large documents
8.  **Loop control prevents issues**: Step limits ensure agents don't run forever

This architecture is powerful because it combines the strengths of different technologies (Python for AI, TypeScript for UI) while keeping the system modular and maintainable. As a beginner, you can start with the basic structure and gradually add more agents, tools, and capabilities as you learn.

