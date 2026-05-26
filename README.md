# Invoice Reconciliation Agent

This is a script for the AI Engineering assessment. It implements a simple agentic workflow that reads a client email, pulls billing and contract data using local mock functions, and drafts a response email resolving the discrepancy.

The project is built using **Python** and **Groq** (powered by the `llama-3.3-70b-versatile` model) for fast and reliable tool calling capabilities.

---

## How to Run It

### 1. Set up a virtual environment

```bash
python -m venv venv
```

#### Activate the environment

**Windows**
```bash
venv\Scripts\activate
```

**Mac/Linux**
```bash
source venv/bin/activate
```

---

### 2. Install the requirements

```bash
pip install -r requirements.txt
```

---

### 3. Add your API key

Create a `.env` file in the root directory and add your Groq API key:

```env
GROQ_API_KEY='your_key'
```

---

### 4. Run the script

```bash
python agent.py
```

---

## Output

Running the script will:

- Print the generated email response to the console
- Create `execution_trace.json`
- Create `raw_message_history.json`

These files are useful for debugging, auditing, and understanding the agent's reasoning flow.

---

## Why the Prompt Is Structured This Way

The system prompt was designed like a lightweight operational runbook.

### Deterministic Workflow

The agent is given clear, ordered steps (**1 through 5**) to ensure it:

1. Reads the client request
2. Pulls billing data
3. Checks contract terms
4. Calculates discrepancies
5. Drafts the final response

This structure reduces the chance of the model skipping critical verification steps.

### Defensive Prompting for Edge Cases

To handle the `INV-999` database timeout edge case, a strict fallback rule was added.

LLMs tend to hallucinate missing information when systems fail, so the prompt explicitly instructs the agent to:

- Stop investigating if it encounters a `502` database timeout
- Avoid guessing any missing data
- Draft a professional apology email instead

This ensures the workflow fails safely and predictably.

---

## Shadow-Mode Deployment Thoughts

If this project were deployed into a real-world **shadow-mode pipeline** (where the AI assists the finance team without directly sending emails), the architecture would look something like this:

### Backend

Wrap the agent inside a lightweight API service using:

- FastAPI
- or Node.js/Express

---

### Database Layer

Instead of saving logs locally as JSON files, the application would store:

- Drafted emails
- Tool outputs
- Execution traces
- Client context

inside a PostgreSQL database.

---

### Human Review Loop

A simple internal review workflow could be implemented using:

- An internal dashboard
- or automation tools like **n8n**
- Slack / Microsoft Teams notifications

The finance team would:

- Review the AI-generated draft
- Compare it with actual billing data
- Approve or edit the response before sending

---

### Continuous Iteration & Improvement

Any edits made by human reviewers could be logged and reused as:

- Few-shot examples
- Prompt refinements
- Evaluation datasets

This would help continuously improve the agent before enabling fully autonomous email delivery.

---