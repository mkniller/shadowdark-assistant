# Speed Tuning Guide

## Current Setup
- Model: **Phi-3-mini-4k-instruct** (3.8B params)
- Response time: **~22 seconds**
- Quality: **Excellent**

## Switch to TinyLlama for Maximum Speed

To get responses in **5-10 seconds** (trade-off: slightly lower quality):

### Step 1: Edit config.py
```bash
cd C:\Users\Matt\GitHub\shadowdark-assistant\backend
notepad config.py
```

Change line 17 from:
```python
LM_STUDIO_MODEL: str = "phi-3-mini-4k-instruct"
```

To:
```python
LM_STUDIO_MODEL: str = "tinyllama-1.1b-chat-v1.0"
```

### Step 2: Restart Backend
1. Stop the current backend (Ctrl+C in terminal or kill the process)
2. Restart:
```bash
cd backend
.venv\Scripts\activate
.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Step 3: Test
Try: `!sd What are ability scores?`

Expected: ~5-10 second response

---

## Model Comparison

| Model | Speed | Quality | Best For |
|-------|-------|---------|----------|
| **TinyLlama 1.1B** | 5-10s | Good | Fast answers, simple questions |
| **Phi-3-mini 3.8B** | 20-25s | Excellent | Balanced speed & quality ✓ |
| **Llama 3.1 8B** | 60s+ | Best | Maximum quality (too slow) |

---

## Additional LM Studio Optimizations

In LM Studio settings:
1. **Settings** → **Inference**
2. Set **Context Length**: 2048 (lower = faster)
3. Enable **Flash Attention** if available
4. Set **Batch Size**: 512 (higher = faster on CPU)

---

## Current Config Settings

Located in: `backend/config.py`

```python
MAX_TOKENS: int = 150        # Max response length
TEMPERATURE: float = 0.3     # Lower = faster, more focused
TOP_K_RESULTS: int = 3       # Number of document chunks to retrieve
```

To make responses even shorter (faster):
- Reduce `MAX_TOKENS` to 100
- Keep `TEMPERATURE` at 0.3 or lower
- Reduce `TOP_K_RESULTS` to 2

---

## Restart Backend After Config Changes

Always restart the backend after editing config.py:

```bash
# Kill the old process first
# Then:
cd backend
.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```
