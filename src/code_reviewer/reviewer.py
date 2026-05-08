"""ReviewerAgent — AI-powered code review via MIMO API."""

from __future__ import annotations

import json

from code_reviewer.llm import MimoLLMClient
from code_reviewer.models import AnalysisResult, CodeFile, ReviewInsight


REVIEW_SYSTEM_PROMPT = """You are an expert Python code reviewer. Analyze the given code and return a JSON array of review insights.

Each insight must have these fields:
- "category": one of "safety", "readability", "performance", "style"
- "severity": one of "error", "warning", "info"
- "message": a concise explanation (1-2 sentences)
- "line_hint": approximate line number (0 if unsure)

Focus on:
- Security issues (injection, unsafe eval, hardcoded secrets, path traversal)
- Readability (naming, complexity, magic numbers)
- Performance (unnecessary copies, O(n^2) patterns, blocking calls)
- Style (PEP 8, Pythonic patterns)

Return ONLY a valid JSON array, no markdown fences, no extra text."""


class ReviewerAgent:
    """Uses MIMO API to provide AI-powered code review insights."""

    def __init__(self, client: MimoLLMClient | None = None):
        self.client = client or MimoLLMClient()

    @property
    def is_available(self) -> bool:
        return self.client.is_configured

    def review(
        self, code_files: list[CodeFile], analysis_results: list[AnalysisResult]
    ) -> list[ReviewInsight]:
        """Run AI review on all files. Returns empty list if API is not configured."""
        if not self.is_available:
            return []

        all_insights: list[ReviewInsight] = []
        for cf in code_files:
            if cf.parse_error or not cf.content.strip():
                continue
            insights = self._review_single_file(cf)
            all_insights.extend(insights)
        return all_insights

    def _review_single_file(self, cf: CodeFile) -> list[ReviewInsight]:
        # Truncate very large files
        content = cf.content
        if len(content) > 8000:
            content = content[:8000] + "\n# ... (truncated)"

        user_prompt = f"File: {cf.path}\nLines: {cf.lines}\n\n```python\n{content}\n```"

        response = self.client.chat(REVIEW_SYSTEM_PROMPT, user_prompt)
        if not response:
            return []

        return self._parse_response(response, cf.path)

    def _parse_response(self, response: str, file_path: str) -> list[ReviewInsight]:
        insights: list[ReviewInsight] = []
        try:
            # Try to extract JSON from response (handle markdown fences)
            text = response.strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[-1]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()
            data = json.loads(text)
            if not isinstance(data, list):
                return []
            for item in data:
                if not isinstance(item, dict):
                    continue
                insights.append(ReviewInsight(
                    file_path=file_path,
                    category=item.get("category", "style"),
                    severity=item.get("severity", "info"),
                    message=item.get("message", ""),
                    line_hint=int(item.get("line_hint", 0)),
                ))
        except (json.JSONDecodeError, ValueError, TypeError):
            pass
        return insights
