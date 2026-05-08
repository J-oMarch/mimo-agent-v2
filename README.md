# MIMO Code Reviewer

Multi-agent automated code review system powered by MIMO API.

Four cooperating agents analyze Python code and generate structured quality reports:

- **ScannerAgent** — AST-based code scanning
- **AnalyzerAgent** — Rule-based static analysis
- **ReviewerAgent** — AI-powered review via MIMO API
- **ReporterAgent** — Report generation with scores

## Quick Start

```bash
pip install -e .

# Local analysis (no API key needed)
code-reviewer --path ./your_project --output ./review_output

# AI-enhanced analysis
MIMO_API_KEY=your_key code-reviewer --path ./your_project --output ./review_output
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MIMO_API_KEY` | API key for MIMO service | (none — local mode) |
| `MIMO_BASE_URL` | API endpoint | `https://api.mimo.ai/v1` |
| `MIMO_MODEL` | Model name | `mimo-chat` |
