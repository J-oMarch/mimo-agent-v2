"""Pipeline orchestrator — chains the four review agents."""

from __future__ import annotations

from code_reviewer.analyzer import AnalyzerAgent
from code_reviewer.llm import MimoLLMClient
from code_reviewer.models import AnalysisResult, ReviewReport
from code_reviewer.reporter import ReporterAgent
from code_reviewer.reviewer import ReviewerAgent
from code_reviewer.scanner import ScannerAgent


class ReviewPipeline:
    """Orchestrates Scanner → Analyzer → Reviewer → Reporter."""

    def __init__(self, llm_client: MimoLLMClient | None = None):
        self.scanner = ScannerAgent()
        self.analyzer = AnalyzerAgent()
        self.reviewer = ReviewerAgent(llm_client or MimoLLMClient())
        self.reporter = ReporterAgent()

    def run(self, path: str, output_dir: str, title: str | None = None) -> dict:
        """Execute the full review pipeline.

        Returns a dict with: score, files_reviewed, output_dir, ai_used, report_path.
        """
        # Step 1: Scan
        code_files = self.scanner.scan_path(path)
        if not code_files:
            return {"error": f"No Python files found at: {path}", "score": 0}

        # Step 2: Analyze
        analysis_results: list[AnalysisResult] = []
        for cf in code_files:
            result = self.analyzer.analyze(cf)
            analysis_results.append(result)

        # Step 3: AI Review (optional)
        ai_used = self.reviewer.is_available
        insights = self.reviewer.review(code_files, analysis_results)

        # Step 4: Report
        review_title = title or f"Code Review: {path}"
        report = self.reporter.generate(review_title, analysis_results, insights, ai_used)
        self.reporter.write_report(report, output_dir)

        return {
            "score": report.total_score,
            "files_reviewed": report.files_reviewed,
            "total_issues": sum(len(r.issues) for r in analysis_results) + len(insights),
            "ai_used": ai_used,
            "output_dir": output_dir,
            "summary": report.summary,
        }
