# Database Setup

## Running Migrations

### Option 1: Supabase Dashboard (Recommended for development)

1. Go to your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Copy and paste the contents of `migrations/001_document_collections.sql`
4. Click **Run**

### Option 2: Supabase CLI

```bash
# Install Supabase CLI
npm install -g supabase

# Login
supabase login

# Link to your project
supabase link --project-ref YOUR_PROJECT_REF

# Run migration
supabase db push
```

## Database Schema Overview

### Document Collections Architecture

The database supports **document collections** where multiple PDFs can belong to one budget:

```
📁 Milwaukee City 2024 Budget (Budget Collection)
  ├── 📄 milwaukee-city-official-2024.pdf (primary)
  ├── 📄 wisconsin-policy-forum-analysis.pdf (analysis)
  └── 📄 citizen-budget-summary.pdf (summary)
```

### Tables

1. **budgets** - Budget collections that users select
2. **budget_documents** - Individual PDFs within a collection
3. **budget_chunks** - Vector embeddings for RAG search (includes document_id for source attribution)
4. **podcasts** - Generated audio content
5. **user_preferences** - User settings

### Key Features

- **Multi-document support**: One budget can have multiple PDFs
- **Source attribution**: Chunks track which document they came from
- **Multi-budget comparison**: Vector search supports filtering by multiple budget IDs
- **Document types**: primary, analysis, summary, amendment, report, other

### Vector Search Function

```sql
-- Search across one or multiple budgets
SELECT * FROM match_budget_chunks(
  query_embedding := 'your_embedding_vector',
  budget_ids := ARRAY['budget-uuid-1', 'budget-uuid-2'], -- Single or multiple
  match_threshold := 0.7,
  match_count := 10
);
```

Returns chunks with:
- Content and metadata
- Budget name and jurisdiction
- Document type and source
- Similarity score

## Example Data

### Creating a Budget Collection with Multiple Documents

```sql
-- Create the budget collection
INSERT INTO budgets (name, jurisdiction, jurisdiction_type, year, budget_type, total_amount)
VALUES ('Milwaukee City 2024 Budget', 'Milwaukee', 'city', 2024, 'combined', 1470000000)
RETURNING id;

-- Add documents to the collection (using the ID from above)
INSERT INTO budget_documents (budget_id, file_name, file_url, document_type, source, page_count)
VALUES
  ('budget-uuid', 'milwaukee-city-official-2024.pdf', 'budgets/...', 'primary', 'City of Milwaukee', 200),
  ('budget-uuid', 'wpf-milwaukee-analysis-2024.pdf', 'budgets/...', 'analysis', 'Wisconsin Policy Forum', 30);
```

## Storage Buckets

The migration creates two storage buckets:

- **budgets** - For PDF uploads
- **podcasts** - For generated audio files

Both are publicly readable but require admin permissions for upload/delete.
