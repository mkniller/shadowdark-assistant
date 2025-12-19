# Shadowdark Assistant - Foundry VTT Module

A Foundry VTT module that provides an `!sd` chat command for querying Shadowdark RPG rulebooks using a local RAG (Retrieval-Augmented Generation) backend.

## Features

- **`!sd` Chat Command**: Ask questions about Shadowdark rules directly in chat
- **RAG-Powered**: Uses your local backend to search rulebook PDFs and generate accurate answers
- **Source Citations**: Shows which rulebook pages were referenced in the answer
- **Configurable**: Backend URL can be configured in module settings

## Prerequisites

- Foundry VTT v13 or higher
- Shadowdark Assistant backend running (see `../backend/`)

## Installation

### Step 1: Configure the Module

1. **Copy the template file**:
   ```bash
   cp scripts/main.js.example scripts/main.js
   ```

2. **Edit `scripts/main.js`** and update the default backend URL (around line 32):
   ```javascript
   default: 'http://localhost:8000'  // Change this to your backend URL
   ```

   Examples:
   - Local backend: `http://localhost:8000`
   - Remote backend: `https://your-server.example.com:8000`
   - Behind Caddy proxy: `https://foundry.yourdomain.com:8000`

### Step 2: Install in Foundry VTT

**Option A: Manual Installation**

1. Copy the entire `foundry-module` folder to your Foundry VTT modules directory:
   - **Windows**: `%localappdata%\FoundryVTT\Data\modules\shadowdark-assistant\`
   - **Linux**: `~/.local/share/FoundryVTT/Data/modules/shadowdark-assistant/`
   - **macOS**: `~/Library/Application Support/FoundryVTT/Data/modules/shadowdark-assistant/`

2. Restart Foundry VTT

**Option B: Symlink (Development)**

Create a symlink from your development directory to Foundry's modules folder:

```bash
# Windows (PowerShell as Admin)
New-Item -ItemType SymbolicLink -Path "%localappdata%\FoundryVTT\Data\modules\shadowdark-assistant" -Target "C:\path\to\shadowdark-assistant\foundry-module"

# Linux/macOS
ln -s /path/to/shadowdark-assistant/foundry-module ~/.local/share/FoundryVTT/Data/modules/shadowdark-assistant
```

### Step 3: Enable the Module

1. Launch Foundry VTT
2. Go to **Game Settings** → **Manage Modules**
3. Enable **Shadowdark Assistant**
4. Click **Save Module Settings**

### Step 4: Configure Backend URL (Optional)

If your backend URL is different from the default, you can change it in module settings:

1. Go to **Game Settings** → **Configure Settings**
2. Find **Shadowdark Assistant** section
3. Update the **Backend URL** field
4. Click **Save Changes**

## Usage

### Basic Query

Type in chat:
```
!sd How does advantage work in combat?
```

The module will:
1. Show a "Consulting Shadowdark rulebooks..." message
2. Query your backend server
3. Display the answer with source citations

### Example Queries

```
!sd What are the rules for magic items?
!sd How do critical hits work?
!sd What is the encumbrance system?
!sd How does stealth work?
```

## Troubleshooting

### "Failed to connect to backend"

**Check:**
1. Is the backend running? Test at: `http://your-backend-url/health`
2. Is the backend URL correct in module settings?
3. Is there a firewall blocking the connection?
4. For HTTPS backends, ensure you have valid SSL certificates

### "Backend returned 500"

**Check:**
1. Backend logs at `../backend/logs/service.log`
2. Is LM Studio running and loaded with a model?
3. Are the rulebook PDFs in place and indexed?

### Commands not working

**Check:**
1. Is the module enabled in Foundry?
2. Did you type `!sd` with a space before your question?
3. Check browser console (F12) for JavaScript errors

## Module Settings

| Setting | Description | Default |
|---------|-------------|---------|
| Backend URL | URL of the RAG backend service | `http://localhost:8000` |

You can change this in **Game Settings** → **Configure Settings** → **Shadowdark Assistant**.

## Files

**Template Files (commit to Git):**
- `scripts/main.js.example` - Main module script template
- `module.json` - Module manifest
- `lang/en.json` - English localization
- `styles/module.css` - Module styles
- `README.md` - This file

**Your Local Files (gitignored):**
- `scripts/main.js` - Your customized script with backend URL

## Development

### File Structure

```
foundry-module/
├── module.json           # Module manifest
├── scripts/
│   ├── main.js.example  # Template (commit this)
│   └── main.js          # Your config (gitignored)
├── styles/
│   └── module.css       # Module styles
├── lang/
│   └── en.json          # Localization
└── README.md            # This file
```

### Adding New Commands

To add new chat commands, edit `scripts/main.js`:

1. Update `COMMAND_PREFIX` or add new command handlers
2. Modify the `chatMessage` hook to recognize new commands
3. Update help text and documentation

### Styling

Customize the appearance by editing `styles/module.css`. CSS classes:

- `.shadowdark-assistant-response` - Main response container
- `.shadowdark-assistant-header` - Response header
- `.shadowdark-assistant-content` - Response content
- `.shadowdark-assistant-sources` - Sources section
- `.shadowdark-assistant-thinking` - "Thinking" message
- `.shadowdark-assistant-error` - Error messages

## API Reference

### Backend Endpoints

**POST /query**
```json
{
  "query": "How does advantage work?",
  "top_k": 3  // optional
}
```

**Response:**
```json
{
  "response": "Advantage in Shadowdark...",
  "sources": [
    {
      "document": "Shadowdark_RPG_Quickstart.pdf",
      "page": 5,
      "relevance": 0.95
    }
  ],
  "query": "How does advantage work?"
}
```

**GET /health**
```json
{
  "status": "healthy",
  "vector_db": "connected",
  "vector_db_docs": 975,
  "lm_studio": "connected"
}
```

## License

This module is part of the Shadowdark Assistant project.

## Support

For issues or questions:
1. Check the backend logs
2. Test the backend health endpoint
3. Check browser console for errors
4. Review this documentation
