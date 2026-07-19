# AI Code Agent

A Simple AI agent built with **Python** and the **Google Gemini API**.

Give it a coding task in plain English, and it will autonomously explore the codebase, read files, make changes, and run the code to verify its work — all within a sandboxed workspace.

```bash
uv run main.py "Fix the bug: 3 + 7 * 2 shouldn't be 20" --verbose
```

```text
 - Calling function: get_files_info
 - Calling function: get_file_content
 - Calling function: write_file
 - Calling function: run_python_file
Final response:
The bug was in the operator precedence table: "+" was set to a higher
precedence than "*". I fixed it and verified that "3 + 7 * 2" now
correctly evaluates to 17.
```

## How It Works

The agent is powered by a simple but powerful idea: **LLM + tools + feedback loop**.

1. The user's task is sent to the Gemini model along with a set of tool declarations.
2. The model doesn't run code itself — it *requests* a function call (name + arguments).
3. The agent executes the requested function locally and appends the result to the conversation.
4. The model sees the result and decides its next step.
5. Steps 2–4 repeat until the model produces a final text answer (capped at 20 iterations).

```text
User: "Fix the bug in the calculator"
  ↓
Model → get_files_info(".")          → sees the project structure
Model → get_file_content("pkg/…")    → reads the buggy code
Model → write_file("pkg/…", fixed)   → applies the fix
Model → run_python_file("tests.py")  → verifies the fix
  ↓
Model → "Done! Here's what I changed…"
```

## Agent Tools

| Tool | Description |
|---|---|
| `get_files_info` | List files in a directory (name, size, file/dir) |
| `get_file_content` | Read a file's contents (truncated at 10,000 chars) |
| `write_file` | Create or overwrite a file, creating parent dirs as needed |
| `run_python_file` | Execute a Python file in a subprocess with a 30s timeout |

**Security by design:** every tool validates its path against a fixed working directory (`./calculator`) before doing anything. The `working_directory` argument is injected by the agent code — the LLM never sees or controls it, so it cannot escape the sandbox with paths like `../` or `/bin`. All tools return strings (including errors), so the model can read failures and adapt instead of crashing.

## Project Structure

```text
├── main.py                  # Entry point: CLI parsing + the agent loop
├── call_function.py         # Tool schemas + dispatcher that executes tool calls
├── prompts.py               # System prompt defining the agent's behavior
├── config.py                # Project-wide settings (e.g. MAX_CHARS)
├── functions/               # The four sandboxed agent tools
│   ├── get_files_info.py
│   ├── get_file_content.py
│   ├── write_file.py
│   └── run_python_file.py
├── calculator/              # Test workspace the agent operates on
│   ├── main.py
│   ├── pkg/
│   │   ├── calculator.py
│   │   └── render.py
│   └── tests.py
└── test_*.py                # Manual test scripts for each tool
```

## Getting Started

### Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (project/package manager)
- A free [Gemini API key](https://aistudio.google.com/)

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/raghad-murad/ai-agent-python.git
cd ai-agent-python

# 2. Install dependencies
uv venv
uv sync

# 3. Add your API key
echo "GEMINI_API_KEY='your_api_key_here'" > .env
```

### Usage

```bash
# Ask the agent about the codebase
uv run main.py "how does the calculator render results to the console?"

# Have it run the tests
uv run main.py "run tests.py and tell me if they pass"

# Give it a bug to fix
uv run main.py "Fix the bug: 3 + 7 * 2 shouldn't be 20"

# Add --verbose to see token usage and full tool call details
uv run main.py "what files are in the root?" --verbose
```

### Testing the Tools Directly

Each tool has a manual test script that exercises valid calls and sandbox violations:

```bash
uv run test_get_files_info.py
uv run test_get_file_content.py
uv run test_write_file.py
uv run test_run_python_file.py
```

## Limitations & Safety Notes

This is a **learning project**, not a production tool:

- The sandbox is a path check + timeout, not real isolation. The agent can run arbitrary Python inside the working directory.
- `write_file` overwrites entire files — commit your work before letting the agent loose on a codebase.
- The Gemini free tier is rate-limited; complex tasks consume several requests per run.