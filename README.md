# Shadowdark Assistant

A fully local RAG (Retrieval-Augmented Generation) system for Foundry VTT that allows players to query Shadowdark rulebooks using `!sd` chat commands.

## Features

- **Fully Local**: No data leaves your PC
- **Fast Retrieval**: ChromaDB vector database optimized for CPU-only systems
- **Foundry Integration**: Simple `!sd` command in chat
- **Source Attribution**: Shows which rulebook and page the answer came from
- **Privacy First**: No API keys, no external services, no telemetry

## Architecture

```
Player types: !sd How does advantage work?
    ↓
Foundry Module intercepts chat message
    ↓
Sends HTTP request to Python Backend
    ↓
Backend retrieves relevant chunks from ChromaDB
    ↓
Backend sends context + query to LM Studio
    ↓
LM Studio generates answer
    ↓
Response displayed in Foundry chat with sources
```

## Prerequisites

- **Windows PC** (with CPU, no GPU required)
- **Python 3.10+**
- **uv** package manager ([Installation guide](https://github.com/astral-sh/uv))
- **LM Studio** ([Download](https://lmstudio.ai/))
- **Foundry VTT** (version 11+)
- **Shadowdark PDFs** (your rulebooks)

## Installation

### Step 1: Clone/Download Project

```bash
cd C:\Users\Matt\GitHub\shadowdark-assistant
```

### Step 2: Set Up Python Backend

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment and install dependencies**:
   ```bash
   uv venv
   .venv\Scripts\activate
   uv pip install -e .
   ```

3. **Add your PDFs**:
   - Place your Shadowdark rulebook PDFs in `backend/data/pdfs/`
   - Example:
     ```
     backend/data/pdfs/
     ├── shadowdark-core-rules.pdf
     ├── shadowdark-quickstart.pdf
     └── cursed-scroll-1.pdf
     ```

### Step 3: Ingest PDFs (One-Time Setup)

This step processes your PDFs and creates the vector database. It takes 10-15 minutes for ~10 PDFs.

```bash
cd backend
uv run python ../scripts/ingest_pdfs.py
```

You should see output like:
```
============================================================
Starting PDF ingestion process
============================================================
Found 3 PDF file(s) to process:
  - shadowdark-core-rules.pdf
  - shadowdark-quickstart.pdf
  - cursed-scroll-1.pdf

Processing: shadowdark-core-rules.pdf
  Created 842 chunks
...
Total chunks created: 1456

Generating embeddings (this may take several minutes)...
Adding to vector store...

============================================================
PDF Ingestion Complete!
============================================================
Successfully ingested:
  - 3 PDF file(s)
  - 1456 text chunks
Total documents in vector store: 1456
```

### Step 4: Configure LM Studio

1. **Download and open LM Studio**

2. **Download a model** (recommended for CPU):
   - Search for "Phi-3-mini-4k-instruct"
   - Download the **Q4_K_M** quantization
   - Alternative (faster): TinyLlama-1.1B-Chat
   - Alternative (better quality): Mistral-7B-Instruct-Q4

3. **Load the model**:
   - Click on the downloaded model
   - Click "Load Model"

4. **Start local server**:
   - Go to "Local Server" tab
   - Click "Start Server"
   - Ensure port is **1234** (default)
   - You should see "Server running on http://localhost:1234"

### Step 5: Install Foundry Module

1. **Copy module to Foundry**:
   ```bash
   # From the project root
   xcopy foundry-module "C:\Users\Matt\AppData\Local\FoundryVTT\Data\modules\shadowdark-assistant" /E /I
   ```

   Or manually copy `foundry-module/` to your Foundry modules directory.

2. **Enable module in Foundry**:
   - Launch Foundry VTT
   - Open or create a world
   - Go to "Manage Modules"
   - Find "Shadowdark Assistant"
   - Check the box to enable it
   - Click "Save Module Settings"

### Step 6: Start the Backend

In your backend directory with the virtual environment activated:

```bash
cd backend
.venv\Scripts\activate
uv run uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Initializing Shadowdark RAG Backend...
INFO:     Loading embedding model: sentence-transformers/all-MiniLM-L6-v2
INFO:     Embedding model loaded successfully
INFO:     ChromaDB initialized with 1456 documents
INFO:     Backend ready!
INFO:     Application startup complete.
```

## Usage

### Testing the Backend

Before using in Foundry, test the backend:

1. Visit http://localhost:8000/docs in your browser
2. Try the `/health` endpoint - should show:
   ```json
   {
     "status": "healthy",
     "vector_db": "connected",
     "vector_db_docs": 1456,
     "lm_studio": "connected"
   }
   ```

3. Try a test query at `/query`:
   ```json
   {
     "query": "What are the core ability scores?"
   }
   ```

### Using in Foundry VTT

1. **Start your Foundry world** with Shadowdark Assistant enabled

2. **Type in chat**:
   ```
   !sd What are the core ability scores?
   ```

3. **Wait for response** (2-6 seconds):
   - You'll see "Consulting Shadowdark rulebooks..."
   - Then the answer with source references

### Example Queries

```
!sd How does advantage work?
!sd What classes are available?
!sd How do I create a character?
!sd What are the rules for critical hits?
!sd List the wizard spells
!sd How does stealth work?
```

## Configuration

### Backend Settings

Edit `backend/config.py`:

```python
# Chunk size for text splitting
CHUNK_SIZE = 500          # Increase for more context per chunk
CHUNK_OVERLAP = 50        # Overlap between chunks

# Number of chunks to retrieve per query
TOP_K_RESULTS = 4         # Increase for more comprehensive answers

# LLM generation settings
MAX_TOKENS = 500          # Reduce for faster responses
TEMPERATURE = 0.7         # 0.0 = deterministic, 1.0 = creative
```

### Foundry Module Settings

In Foundry, go to **Module Settings** → **Shadowdark Assistant**:
- **Backend URL**: Default is `http://localhost:8000`

## Troubleshooting

### "Failed to connect to Shadowdark Assistant backend"

**Cause**: Backend not running

**Solution**:
```bash
cd backend
.venv\Scripts\activate
uv run uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### "LM Studio disconnected" in health check

**Cause**: LM Studio server not running

**Solution**:
1. Open LM Studio
2. Load a model
3. Go to "Local Server" tab
4. Click "Start Server"

### Responses are slow (10+ seconds)

**Cause**: Model too large for CPU

**Solutions**:
- Use a smaller model (TinyLlama-1.1B)
- Reduce `MAX_TOKENS` in `config.py`
- Enable CPU optimizations in LM Studio settings

### Answers are not relevant

**Cause**: Retrieval not finding the right chunks

**Solutions**:
- Increase `TOP_K_RESULTS` to 5-6 in `config.py`
- Increase `CHUNK_SIZE` to 600-700
- Check that PDFs were ingested correctly

### "No PDF files found" during ingestion

**Cause**: PDFs not in correct directory

**Solution**: Place PDFs in `backend/data/pdfs/`

### Module not appearing in Foundry

**Causes**:
- Directory name doesn't match `module.json` id
- `module.json` has invalid JSON

**Solution**:
- Ensure directory is named `shadowdark-assistant`
- Validate `module.json` syntax
- Restart Foundry

## Performance Expectations

On a typical CPU-only system:

| Operation | Time |
|-----------|------|
| PDF Ingestion (one-time) | 10-15 min for 10 PDFs |
| Query Processing | 2-6 seconds |
| - Embedding query | <100ms |
| - ChromaDB retrieval | <200ms |
| - LLM generation | 2-5 seconds |

## Advanced: Re-indexing PDFs

If you add or update PDFs:

1. **Delete the old database**:
   ```bash
   rmdir /s backend\data\chroma_db
   ```

2. **Re-run ingestion**:
   ```bash
   cd backend
   uv run python ../scripts/ingest_pdfs.py
   ```

3. **Restart the backend**

## Project Structure

```
shadowdark-assistant/
├── backend/                  # Python RAG service
│   ├── main.py              # FastAPI server
│   ├── config.py            # Configuration
│   ├── rag/                 # RAG components
│   │   ├── embeddings.py    # Sentence transformers
│   │   ├── vector_store.py  # ChromaDB wrapper
│   │   ├── pdf_processor.py # PDF extraction
│   │   └── query_engine.py  # Query orchestration
│   ├── llm/
│   │   └── lm_studio.py     # LM Studio client
│   ├── data/
│   │   ├── pdfs/            # YOUR PDFs GO HERE
│   │   └── chroma_db/       # Vector database (auto-created)
│   └── pyproject.toml       # Python dependencies
│
├── foundry-module/          # Foundry VTT module
│   ├── module.json          # Module manifest
│   ├── scripts/main.js      # Chat integration
│   ├── styles/module.css    # Styling
│   └── lang/en.json         # Localization
│
├── scripts/
│   └── ingest_pdfs.py       # PDF ingestion script
│
└── README.md                # This file
```

## Technology Stack

- **Backend**: FastAPI (Python)
- **Vector DB**: ChromaDB
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2
- **PDF Processing**: PyMuPDF
- **Text Chunking**: LangChain
- **LLM**: LM Studio (local inference)
- **Frontend**: Vanilla JavaScript (Foundry module)

## Security & Privacy

- **100% Local**: All processing happens on your PC
- **No External APIs**: No internet connection required after setup
- **No Telemetry**: ChromaDB telemetry disabled
- **No API Keys**: LM Studio doesn't require authentication
- **Localhost Only**: Backend only accessible from your machine

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Verify all services are running (backend, LM Studio)
3. Check logs in the backend terminal

## License

This project is provided as-is for personal use.

## Credits

- Built for the Shadowdark RPG by Kelsey Dionne
- Uses ChromaDB for vector storage
- Powered by sentence-transformers
- LM Studio for local LLM inference
