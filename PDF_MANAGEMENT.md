# PDF Management Guide

## View Currently Indexed PDFs

To see what PDFs are currently in the vector database:

```bash
cd backend
.venv\Scripts\activate
.venv\Scripts\python.exe ../scripts/remove_pdf.py
```

This will show:
- Total documents (chunks) in database
- List of all PDF sources
- Number of chunks per PDF

---

## Remove Specific PDFs

### Option 1: Remove One PDF (Keep Others)

Use this when you want to remove just one or a few PDFs without re-indexing everything.

**Step 1: List indexed PDFs**
```bash
cd backend
.venv\Scripts\activate
.venv\Scripts\python.exe ../scripts/remove_pdf.py
```

**Step 2: Remove specific PDF**
```bash
.venv\Scripts\python.exe ../scripts/remove_pdf.py "EXACT_FILENAME.pdf"
```

**Example:**
```bash
.venv\Scripts\python.exe ../scripts/remove_pdf.py "Shadowdark Game Master Screen - V2.pdf"
```

**Note:** Filename must match EXACTLY (case-sensitive).

### Option 2: Reset Everything (Nuclear Option)

Use this when you want to start fresh with a new set of PDFs.

**Step 1: Reset the database**
```bash
cd backend
.venv\Scripts\activate
.venv\Scripts\python.exe ../scripts/reset_database.py
```

Type `yes` to confirm deletion.

**Step 2: Remove unwanted PDFs from disk**
```bash
# Navigate to PDF directory
cd backend/data/pdfs

# Remove PDFs you don't want (Windows Explorer or command line)
del "unwanted-file.pdf"
```

**Step 3: Re-ingest remaining PDFs**
```bash
cd backend
.venv\Scripts\python.exe ../scripts/ingest_pdfs.py
```

This will index only the PDFs still in the `backend/data/pdfs/` directory.

---

## Add New PDFs

To add new PDFs to the existing database:

**Step 1: Copy PDF to directory**
```bash
# Copy new PDF to:
backend/data/pdfs/
```

**Step 2: Create incremental ingestion script**

Currently, you need to run the full ingestion script, which will skip already-indexed files.

**Simple approach:**
```bash
# Temporarily move existing PDFs out
mkdir temp_pdfs
move backend\data\pdfs\*.pdf temp_pdfs\

# Keep only the new PDF in the pdfs directory
copy "C:\path\to\new.pdf" backend\data\pdfs\

# Ingest the new PDF
cd backend
.venv\Scripts\python.exe ../scripts/ingest_pdfs.py

# Move old PDFs back
move temp_pdfs\*.pdf backend\data\pdfs\
```

---

## Update a PDF (Replace Old Version)

When you have an updated version of a PDF:

**Step 1: Remove the old version from database**
```bash
cd backend
.venv\Scripts\activate
.venv\Scripts\python.exe ../scripts/remove_pdf.py "Old_Version.pdf"
```

**Step 2: Delete old PDF file**
```bash
del backend\data\pdfs\Old_Version.pdf
```

**Step 3: Add new PDF**
```bash
copy "C:\path\to\New_Version.pdf" backend\data\pdfs\
```

**Step 4: Ingest new PDF**
```bash
cd backend
.venv\Scripts\python.exe ../scripts/ingest_pdfs.py
```

---

## Check Database Size

To see how many chunks are indexed:

```bash
curl http://localhost:8000/stats
```

Returns:
```json
{
  "total_documents": 2299,
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "chunk_size": 500,
  "chunk_overlap": 50
}
```

---

## Troubleshooting

### "PDF not found" when trying to remove

The filename must match EXACTLY as it appears in the database, including:
- Exact capitalization
- Spaces
- Special characters
- File extension

**Solution:** List all PDFs first to see exact names:
```bash
.venv\Scripts\python.exe ../scripts/remove_pdf.py
```

Then copy/paste the exact filename.

### Database seems corrupted

If the database is behaving strangely:

1. **Backup PDFs** (copy them somewhere safe)
2. **Reset database:**
   ```bash
   .venv\Scripts\python.exe ../scripts/reset_database.py
   ```
3. **Re-ingest:**
   ```bash
   .venv\Scripts\python.exe ../scripts/ingest_pdfs.py
   ```

### Backend needs restart after changes

After adding/removing PDFs, the backend automatically uses the updated database. No restart needed!

---

## Current Indexed PDFs

As of initial setup, you have:
- Shadowdark_RPG_-_V4-8.pdf (975 chunks)
- Cursed Scroll 1-6 (various chunks)
- Shadowdark Player Quickstart
- Shadowdark Game Master Quickstart
- Shadowdark Game Master Screen (0 chunks - no extractable text)

**Total: 2299 chunks**

You might want to remove "Shadowdark Game Master Screen - V2.pdf" since it has no text:
```bash
.venv\Scripts\python.exe ../scripts/remove_pdf.py "Shadowdark Game Master Screen - V2.pdf"
```
