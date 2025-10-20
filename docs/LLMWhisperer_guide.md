# LLMWhisperer Integration Guide for Budget Explorer

## Overview

LLMWhisperer is a document processing service that converts PDFs and scanned documents into LLM-ready text format. For the Budget Explorer app, we'll use it to process budget PDFs uploaded by administrators.

## Why LLMWhisperer?

Budget documents are complex PDFs with:
- Multi-column layouts
- Tables and financial data
- Headers, footers, and page numbers
- Mixed fonts and formatting

LLMWhisperer preserves the layout and structure, making it ideal for RAG (Retrieval-Augmented Generation) applications.

## Installation

### For Backend (Python)

```bash
pip install llmwhisperer-client
```

### For Frontend (Node.js/TypeScript)

```bash
npm install llmwhisperer-client
```

## Configuration

### Environment Variables

Add to your `.env` file:

```bash
# Backend (.env)
LLMWHISPERER_API_KEY="your-api-key-here"
LLMWHISPERER_BASE_URL="https://llmwhisperer-api.us-central.unstract.com/api/v2"
# Use EU region if needed: https://llmwhisperer-api.eu-west.unstract.com/api/v2
```

## Implementation Options

### Option 1: Backend Processing (Recommended)

Process documents in the Python backend using the Document Processor Agent.

**Advantages:**
- Keeps API keys secure on the server
- Better for large files
- Can use Python's async capabilities
- Integrates cleanly with Google ADK agents

### Option 2: Frontend Processing

Process documents in the Next.js API route.

**Advantages:**
- Direct upload from browser
- Real-time progress updates easier to implement
- Can use JavaScript/TypeScript throughout

**For this project, we recommend Option 1 (Backend Processing).**

## Backend Implementation (Python)

### 1. Create the LLMWhisperer Tool

**`backend/tools/document_tools.py`**

```python
import os
import asyncio
from llmwhisperer.client import LLMWhispererClientV2
from google.adk.tools import Tool
from pydantic import BaseModel, Field

# Initialize LLMWhisperer client
llm_whisperer = LLMWhispererClientV2({
    'apiKey': os.environ.get('LLMWHISPERER_API_KEY'),
    'baseUrl': os.environ.get('LLMWHISPERER_BASE_URL')
})

class ProcessDocumentInput(BaseModel):
    file_path: str = Field(description="Path to the PDF file to process")
    mode: str = Field(default="form", description="Processing mode: native_text, low_cost, high_quality, form, or table")
    pages_to_extract: str = Field(default="", description="Pages to extract (e.g., '1-5,7,21-')")

async def process_with_llmwhisperer(
    file_path: str, 
    mode: str = "form",
    pages_to_extract: str = ""
):
    """
    Process a PDF document with LLMWhisperer.
    
    Returns the extracted text and metadata.
    """
    try:
        # Read the file
        with open(file_path, 'rb') as file:
            file_content = file.read()
        
        # Configure whisper parameters
        whisper_params = {
            'mode': mode,
            'output_mode': 'layout_preserving',  # Preserves document structure
            'page_seperator': '<<<PAGE_BREAK>>>',  # Custom page separator
            'waitForCompletion': True,  # Wait for processing to complete
            'waitTimeout': 300,  # 5 minutes timeout
        }
        
        # Add pages filter if specified
        if pages_to_extract:
            whisper_params['pages_to_extract'] = pages_to_extract
        
        # Process the document
        result = await asyncio.to_thread(
            llm_whisperer.whisper,
            file_path=file_path,
            **whisper_params
        )
        
        # Extract the text and metadata
        extracted_text = result['extraction']['result_text']
        metadata = result['extraction']['metadata']
        
        return {
            'success': True,
            'text': extracted_text,
            'metadata': metadata,
            'whisper_hash': result['whisper_hash'],
            'page_count': metadata.get('page_count', 0),
            'processing_time': metadata.get('processing_time_seconds', 0)
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

# Create the tool
process_document_tool = Tool(
    name="process_with_llmwhisperer",
    description="Process a budget PDF document and extract text using LLMWhisperer",
    input_schema=ProcessDocumentInput,
    execute=process_with_llmwhisperer,
)
```

### 2. Integrate with Document Processor Agent

**`backend/agents/document_processor.py`**

```python
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from tools.document_tools import process_document_tool

document_processor_agent = LlmAgent(
    model="gemini-2.5-flash",
    name="document_processor",
    description="Processes budget documents and prepares them for RAG",
    instruction="""
    You are a document processing specialist for civic budget documents.
    
    YOUR PROCESS:
    1. Receive Upload: Accept PDF from admin user
    2. Validate Document: Check if it's a valid budget document
    3. Process with LLMWhisperer: Convert to LLM-ready format using the process_with_llmwhisperer tool
    4. Extract Metadata: Identify jurisdiction, year, type, total budget
    5. Chunk Document: Split into semantic chunks by department/section
    6. Generate Embeddings: Create vectors using Gemini
    7. Store in Vector DB: Save to Supabase with metadata
    
    PROCESSING MODES:
    - Use 'form' mode for budget documents with forms and structured layouts (default)
    - Use 'table' mode for financial reports with dense tables
    - Use 'high_quality' mode if the PDF is scanned or low quality
    - Use 'native_text' mode for clean, digitally-generated PDFs
    
    Always provide progress updates and handle errors gracefully.
    """,
    tools=[
        AgentTool(process_document_tool),
        # ... other tools
    ],
    output_key="document_processing_response",
)
```

### 3. Complete Document Processing Flow

**`backend/tools/document_tools.py`** (continued)

```python
import re
from supabase import create_client

supabase = create_client(
    os.environ.get('SUPABASE_URL'),
    os.environ.get('SUPABASE_KEY')
)

async def chunk_document(text: str, metadata: dict, chunk_size: int = 1000):
    """
    Split document into semantic chunks.
    Preserves department boundaries and page breaks.
    """
    # Split by page breaks
    pages = text.split('<<<PAGE_BREAK>>>')
    
    chunks = []
    chunk_id = 0
    
    for page_num, page_text in enumerate(pages, start=1):
        # Split page into sections (by headers or departments)
        # This is a simple implementation - you can make it more sophisticated
        sections = re.split(r'\n(?=[A-Z][A-Z\s]+:)', page_text)
        
        for section in sections:
            # Skip empty sections
            if not section.strip():
                continue
            
            # If section is too large, split it further
            if len(section) > chunk_size:
                # Split by paragraphs
                paragraphs = section.split('\n\n')
                current_chunk = ""
                
                for para in paragraphs:
                    if len(current_chunk) + len(para) < chunk_size:
                        current_chunk += para + "\n\n"
                    else:
                        if current_chunk:
                            chunks.append({
                                'id': chunk_id,
                                'content': current_chunk.strip(),
                                'page_number': page_num,
                                'metadata': metadata
                            })
                            chunk_id += 1
                        current_chunk = para + "\n\n"
                
                # Add remaining text
                if current_chunk:
                    chunks.append({
                        'id': chunk_id,
                        'content': current_chunk.strip(),
                        'page_number': page_num,
                        'metadata': metadata
                    })
                    chunk_id += 1
            else:
                chunks.append({
                    'id': chunk_id,
                    'content': section.strip(),
                    'page_number': page_num,
                    'metadata': metadata
                })
                chunk_id += 1
    
    return chunks

async def generate_embeddings(chunks: list):
    """
    Generate embeddings for chunks using Gemini.
    """
    import google.generativeai as genai
    
    genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
    
    embeddings = []
    
    for chunk in chunks:
        # Generate embedding
        result = genai.embed_content(
            model="models/text-embedding-004",
            content=chunk['content'],
            task_type="retrieval_document"
        )
        
        embeddings.append({
            'chunk_id': chunk['id'],
            'embedding': result['embedding'],
            'content': chunk['content'],
            'page_number': chunk['page_number'],
            'metadata': chunk['metadata']
        })
    
    return embeddings

async def store_in_vector_db(budget_id: str, embeddings: list):
    """
    Store chunks and embeddings in Supabase.
    """
    for item in embeddings:
        supabase.table('budget_chunks').insert({
            'budget_id': budget_id,
            'content': item['content'],
            'page_number': item['page_number'],
            'department': item['metadata'].get('department'),
            'embedding': item['embedding']
        }).execute()
    
    return {'success': True, 'chunks_stored': len(embeddings)}
```

## Processing Modes Explained

### For Budget Documents

| Mode | When to Use | Example |
|------|-------------|---------|
| **form** (Default) | Budget documents with forms, checkboxes, structured layouts | Operating budgets with department forms |
| **table** | Financial reports with dense tables | Budget summary tables, financial statements |
| **high_quality** | Scanned or low-quality PDFs | Old budget documents, photocopied pages |
| **native_text** | Clean, digitally-generated PDFs | Modern budget PDFs created from Word/Excel |

### Recommended Approach

Start with **`form`** mode as the default. If results are poor, try:
1. **`table`** mode for table-heavy sections
2. **`high_quality`** mode for scanned documents
3. **`native_text`** mode for clean digital PDFs

## Complete Workflow Example

```python
# This is what happens when an admin uploads a budget PDF

async def process_budget_document(file_path: str, budget_metadata: dict):
    """
    Complete workflow for processing a budget document.
    """
    
    # Step 1: Process with LLMWhisperer
    print("Step 1: Processing with LLMWhisperer...")
    whisper_result = await process_with_llmwhisperer(
        file_path=file_path,
        mode="form"
    )
    
    if not whisper_result['success']:
        return {'error': whisper_result['error']}
    
    extracted_text = whisper_result['text']
    
    # Step 2: Extract metadata from text
    print("Step 2: Extracting metadata...")
    # Use LLM to extract jurisdiction, year, total budget, etc.
    # (Implementation depends on your metadata extraction logic)
    
    # Step 3: Chunk the document
    print("Step 3: Chunking document...")
    chunks = await chunk_document(extracted_text, budget_metadata)
    print(f"Created {len(chunks)} chunks")
    
    # Step 4: Generate embeddings
    print("Step 4: Generating embeddings...")
    embeddings = await generate_embeddings(chunks)
    
    # Step 5: Store in Supabase
    print("Step 5: Storing in vector database...")
    store_result = await store_in_vector_db(
        budget_id=budget_metadata['id'],
        embeddings=embeddings
    )
    
    return {
        'success': True,
        'chunks_processed': len(chunks),
        'whisper_hash': whisper_result['whisper_hash'],
        'page_count': whisper_result['page_count']
    }
```

## Frontend Integration

### Admin Upload Component

**`frontend/src/app/admin/page.tsx`**

```tsx
"use client";

import { useState } from "react";
import { createClient } from "@/lib/supabase";
import { useCopilotAction } from "@copilotkit/react-core";

export default function AdminPage() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState("");

  const processDocumentAction = useCopilotAction({
    name: "processDocument",
    description: "Process a budget PDF with LLMWhisperer",
    parameters: [
      {
        name: "fileName",
        type: "string",
        description: "The name of the uploaded file",
      },
      {
        name: "fileUrl",
        type: "string",
        description: "The Supabase storage URL of the file",
      },
    ],
    handler: async ({ fileName, fileUrl }) => {
      setProgress(`Processing ${fileName}...`);
      // The actual processing happens in the Python backend
      // This just triggers the agent
    },
  });

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setProgress("Uploading file...");

    const supabase = createClient();
    
    // Upload to Supabase Storage
    const { data, error } = await supabase.storage
      .from("budgets")
      .upload(`${Date.now()}_${file.name}`, file);

    if (error) {
      alert("Error uploading: " + error.message);
      setUploading(false);
      return;
    }

    // Get public URL
    const { data: urlData } = supabase.storage
      .from("budgets")
      .getPublicUrl(data.path);

    // Trigger document processing agent
    await processDocumentAction.run({
      fileName: file.name,
      fileUrl: urlData.publicUrl,
    });

    setProgress("Processing complete!");
    setUploading(false);
  };

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold mb-4">Upload Budget Document</h1>
      
      <input
        type="file"
        accept=".pdf"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
        className="mb-4"
      />
      
      <button
        onClick={handleUpload}
        disabled={!file || uploading}
        className="bg-blue-500 text-white px-4 py-2 rounded disabled:bg-gray-300"
      >
        {uploading ? "Processing..." : "Upload & Process"}
      </button>

      {progress && (
        <div className="mt-4 p-4 bg-blue-50 rounded">
          <p>{progress}</p>
        </div>
      )}
    </div>
  );
}
```

## Error Handling

```python
async def process_with_llmwhisperer_safe(file_path: str, mode: str = "form"):
    """
    Wrapper with error handling and retries.
    """
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            result = await process_with_llmwhisperer(file_path, mode)
            
            if result['success']:
                return result
            else:
                # If mode fails, try alternative modes
                if mode == "form":
                    print("Form mode failed, trying table mode...")
                    mode = "table"
                elif mode == "table":
                    print("Table mode failed, trying high_quality mode...")
                    mode = "high_quality"
                else:
                    return result  # All modes failed
                
                retry_count += 1
                
        except Exception as e:
            print(f"Error on attempt {retry_count + 1}: {str(e)}")
            retry_count += 1
            await asyncio.sleep(2)  # Wait before retry
    
    return {
        'success': False,
        'error': 'Failed after maximum retries'
    }
```

## Cost Optimization

LLMWhisperer charges based on the number of pages processed. To optimize costs:

1. **Use `native_text` mode first** for digitally-generated PDFs (fastest and cheapest)
2. **Extract specific pages** using `pages_to_extract` parameter if you only need certain sections
3. **Cache results** using the `whisper_hash` to avoid reprocessing the same document
4. **Use webhooks** for async processing of large documents instead of polling

## Testing

```python
# Test the LLMWhisperer integration
async def test_llmwhisperer():
    result = await process_with_llmwhisperer(
        file_path="sample_budget.pdf",
        mode="form"
    )
    
    print(f"Success: {result['success']}")
    print(f"Pages: {result['page_count']}")
    print(f"Processing time: {result['processing_time']}s")
    print(f"Text preview: {result['text'][:500]}...")

# Run the test
import asyncio
asyncio.run(test_llmwhisperer())
```

## Summary

LLMWhisperer integration provides:

✅ **Layout-preserving text extraction** - Maintains document structure for better RAG
✅ **Multiple processing modes** - Optimized for different document types
✅ **Async processing** - Handles large documents without blocking
✅ **Error handling** - Fallback modes and retries
✅ **Cost-effective** - Choose the right mode for your document type

This integration is a critical component of the Budget Explorer's document processing pipeline, enabling accurate extraction of budget data for the RAG system.

