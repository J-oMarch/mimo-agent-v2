"""Data models for the code review pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class FunctionInfo:
    name: str
    lineno: int
    end_lineno: int
    args: list[str]
    has_docstring: bool
    decorators: list[str]


@dataclass(frozen=True)
class ClassInfo:
    name: str
    lineno: int
    end_lineno: int
    methods: list[FunctionInfo]
    has_docstring: bool
    bases: list[str]


@dataclass(frozen=True)
class CodeFile:
    path: str
    content: str
    lines: int
    functions: list[FunctionInfo]
    classes: list[ClassInfo]
    imports: list[str]
    comment_lines: int
    parse_error: str | None = None


@dataclass(frozen=True)
class Issue:
    file_path: str
    line: int
    rule: str
    severity: str  # "error", "warning", "info"
    message: str


@dataclass(frozen=True)
class AnalysisResult:
    file_path: str
    functions: list[FunctionInfo]
    classes: list[ClassInfo]
    complexity_score: int
    issues: list[Issue]
    lines_of_code: int
    comment_ratio: float


@dataclass(frozen=True)
class ReviewInsight:
    file_path: str
    category: str  # "safety", "readability", "performance", "style"
    severity: str  # "error", "warning", "info"
    message: str
    line_hint: int = 0


@dataclass(frozen=True)
class ReviewReport:
    title: str
    summary: str
    total_score: int  # 0-100
    files_reviewed: int
    analysis_results: list[AnalysisResult]
    insights: list[ReviewInsight]
    ai_review_used: bool
    generated_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
