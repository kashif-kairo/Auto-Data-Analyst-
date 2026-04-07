# 📊 Auto Data Analyst — Chat with CSV

An AI-powered data analysis tool that lets you upload any CSV file and ask questions in plain English. The system analyses your data, executes safe Pandas code, and renders Plotly visualizations — all in a sleek Streamlit interface.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📂 CSV Upload | Drag-and-drop or browse for any CSV file |
| 🤖 AI Chat | Ask questions in natural language |
| 🔍 Auto-insights | LLM returns plain-English analysis |
| 📈 Auto-charts | Bar, line, pie, scatter, histogram via Plotly |
| 🔒 Safe execution | Sandboxed — no OS/file/system access |
| 📅 Date detection | Auto-converts date-like columns |
| 💡 Suggestions | 3 context-aware example questions per dataset |

---

## 🚀 Quick Start

### 1. Clone / download the project

```bash
git clone https://github.com/yourname/auto-data-analyst.git
cd auto-data-analyst
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get an OpenRouter API key

1. Go to [openrouter.ai](https://openrouter.ai)
2. Create a free account
3. Navigate to **Keys** → **Create Key**
4. Copy your `sk-or-...` key

### 5. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## 🔧 Configuration

All configuration is done through the **sidebar** — no `.env` file needed:

| Setting | Description |
|---|---|
| OpenRouter API Key | Your `sk-or-...` key from openrouter.ai |
| Model | Choose any supported LLM (default: `gpt-4o-mini`) |

---

## 📁 Project Structure

```
auto_data_analyst/
├── app.py              # Main Streamlit UI + rendering logic
├── utils.py            # LLM API calls + safe code execution
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🏗️ Architecture

```
User Query
    │
    ▼
OpenRouter LLM API
    │
    ▼
JSON Response: { analysis, code, chart }
    │
    ├──► analysis  → Displayed as insight text
    ├──► code      → Sandboxed exec() against df
    │       │
    │       └──► result (DataFrame / Series / scalar)
    │               └──► Displayed as table
    └──► chart     → Plotly figure from result
                        └──► Displayed as interactive chart
```

---

## 🔒 Security

The code execution sandbox:
- Only exposes `df` (the user's DataFrame) and `pd` (Pandas)
- Blocks all imports
- Blocks `os`, `sys`, `subprocess`, `open()`, `eval()`, `exec()`
- Blocks all dunder attributes (`__builtins__`, etc.)
- Uses `{"__builtins__": {}}` to strip built-in access
- Wraps everything in `try/except` with traceback capped at 3 frames

---

## 💡 Example Questions

- *What is the average sales by category? Show a bar chart.*
- *Show the distribution of prices as a histogram.*
- *Which product has the highest total revenue?*
- *How does revenue change over time? Line chart.*
- *What are the top 10 customers by order value?*

---

## 🧠 LLM Prompt Design

The system prompt instructs the model to return **strict JSON only**:

```json
{
  "analysis": "Plain English insight",
  "code": "pandas code storing result in 'result'",
  "chart": "bar | line | pie | scatter | histogram | none"
}
```

Temperature is set to `0.2` for consistent, structured output.

---

## 📦 Supported Models (via OpenRouter)

- `openai/gpt-4o-mini` ← recommended (fast + cheap)
- `openai/gpt-4o`
- `anthropic/claude-3-haiku`
- `anthropic/claude-3.5-sonnet`
- `google/gemini-flash-1.5`
- `meta-llama/llama-3.1-8b-instruct`

---

## 🤝 Contributing

PRs welcome! Ideas for improvement:
- Multi-file upload support
- Export chat history as PDF
- Auto-summary on upload
- Streaming LLM responses

---

## 📄 License

MIT — free to use, modify, and distribute.