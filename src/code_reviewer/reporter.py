"""ReporterAgent — Generates review reports and scores."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from code_reviewer.models import AnalysisResult, ReviewInsight, ReviewReport


SEVERITY_PENALTY = {"error": 5, "warning": 2, "info": 1}


class ReporterAgent:
    """Generates Markdown and JSON reports from analysis results and insights."""

    def generate(
        self,
        title: str,
        analysis_results: list[AnalysisResult],
        insights: list[ReviewInsight],
        ai_review_used: bool,
    ) -> ReviewReport:
        total_score = self._calc_score(analysis_results, insights)
        files_reviewed = len(analysis_results)
        summary = self._build_summary(analysis_results, insights, total_score, ai_review_used)

        return ReviewReport(
            title=title,
            summary=summary,
            total_score=total_score,
            files_reviewed=files_reviewed,
            analysis_results=analysis_results,
            insights=insights,
            ai_review_used=ai_review_used,
        )

    def write_report(self, report: ReviewReport, output_dir: str) -> None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)

        md = self._render_markdown(report)
        (out / "review_report.md").write_text(md, encoding="utf-8")

        scores = self._render_json(report)
        (out / "review_scores.json").write_text(scores, encoding="utf-8")

    def _calc_score(
        self, results: list[AnalysisResult], insights: list[ReviewInsight]
    ) -> int:
        score = 100
        # Deduct for static analysis issues
        for r in results:
            for issue in r.issues:
                score -= SEVERITY_PENALTY.get(issue.severity, 1)
        # Deduct for AI insights
        for insight in insights:
            score -= SEVERITY_PENALTY.get(insight.severity, 1)
        return max(0, min(100, score))

    def _build_summary(
        self,
        results: list[AnalysisResult],
        insights: list[ReviewInsight],
        score: int,
        ai_used: bool,
    ) -> str:
        total_issues = sum(len(r.issues) for r in results) + len(insights)
        errors = sum(1 for r in results for i in r.issues if i.severity == "error")
        errors += sum(1 for i in insights if i.severity == "error")
        warnings = sum(1 for r in results for i in r.issues if i.severity == "warning")
        warnings += sum(1 for i in insights if i.severity == "warning")

        parts = [f"Reviewed {len(results)} file(s), score: {score}/100."]
        if total_issues == 0:
            parts.append("No issues found — clean code!")
        else:
            parts.append(f"Found {total_issues} issue(s): {errors} error(s), {warnings} warning(s).")
        if ai_used:
            parts.append("AI-enhanced review (MIMO API) was applied.")
        return " ".join(parts)

    def _render_markdown(self, report: ReviewReport) -> str:
        lines = [
            f"# Code Review Report: {report.title}",
            "",
            f"**Generated:** {report.generated_at}  ",
            f"**Score:** {report.total_score}/100  ",
            f"**Files reviewed:** {report.files_reviewed}  ",
            f"**AI review:** {'Yes (MIMO API)' if report.ai_review_used else 'No (local mode)'}  ",
            "",
            "## Summary",
            "",
            report.summary,
            "",
        ]

        # Per-file analysis
        lines.append("## File Analysis")
        lines.append("")
        for ar in report.analysis_results:
            lines.append(f"### `{ar.file_path}`")
            lines.append("")
            lines.append(f"- Lines of code: {ar.lines_of_code}")
            lines.append(f"- Functions: {len(ar.functions)}")
            lines.append(f"- Classes: {len(ar.classes)}")
            lines.append(f"- Complexity score: {ar.complexity_score}")
            lines.append(f"- Comment ratio: {ar.comment_ratio:.1%}")
            if ar.issues:
                lines.append("")
                lines.append("| Severity | Rule | Line | Message |")
                lines.append("|----------|------|------|---------|")
                for issue in ar.issues:
                    lines.append(
                        f"| {issue.severity} | {issue.rule} | {issue.line} | {issue.message} |"
                    )
            lines.append("")

        # AI insights
        if report.insights:
            lines.append("## AI Review Insights")
            lines.append("")
            lines.append("| File | Category | Severity | Line | Message |")
            lines.append("|------|----------|----------|------|---------|")
            for ins in report.insights:
                lines.append(
                    f"| `{ins.file_path}` | {ins.category} | {ins.severity} "
                    f"| {ins.line_hint} | {ins.message} |"
                )
            lines.append("")

        return "\n".join(lines)

    def _render_json(self, report: ReviewReport) -> str:
        data = {
            "title": report.title,
            "generated_at": report.generated_at,
            "total_score": report.total_score,
            "files_reviewed": report.files_reviewed,
            "ai_review_used": report.ai_review_used,
            "summary": report.summary,
            "file_scores": [],
            "all_issues": [],
            "ai_insights": [],
        }
        for ar in report.analysis_results:
            data["file_scores"].append({
                "file": ar.file_path,
                "lines": ar.lines_of_code,
                "functions": len(ar.functions),
                "classes": len(ar.classes),
                "complexity": ar.complexity_score,
                "comment_ratio": ar.comment_ratio,
                "issue_count": len(ar.issues),
            })
            for issue in ar.issues:
                data["all_issues"].append({
                    "file": issue.file_path,
                    "line": issue.line,
                    "rule": issue.rule,
                    "severity": issue.severity,
                    "message": issue.message,
                })
        for ins in report.insights:
            data["ai_insights"].append({
                "file": ins.file_path,
                "category": ins.category,
                "severity": ins.severity,
                "line": ins.line_hint,
                "message": ins.message,
            })
        return json.dumps(data, indent=2, ensure_ascii=False)
