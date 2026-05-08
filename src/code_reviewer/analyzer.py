"""AnalyzerAgent — Rule-based static code analysis."""

from __future__ import annotations

import ast

from code_reviewer.models import AnalysisResult, CodeFile, Issue


class AnalyzerAgent:
    """Analyzes CodeFile objects and produces structural analysis with issues."""

    def analyze(self, code_file: CodeFile) -> AnalysisResult:
        issues: list[Issue] = []

        if code_file.parse_error:
            issues.append(Issue(
                file_path=code_file.path, line=1, rule="parse-error",
                severity="error", message=code_file.parse_error,
            ))
            return AnalysisResult(
                file_path=code_file.path, functions=[], classes=[],
                complexity_score=0, issues=issues,
                lines_of_code=code_file.lines, comment_ratio=0.0,
            )

        # Rule checks
        issues.extend(self._check_functions(code_file))
        issues.extend(self._check_bare_except(code_file))
        issues.extend(self._check_mutable_defaults(code_file))
        issues.extend(self._check_unused_imports(code_file))
        issues.extend(self._check_long_functions(code_file))

        complexity = self._calc_complexity(code_file)
        comment_ratio = (
            code_file.comment_lines / code_file.lines if code_file.lines > 0 else 0.0
        )

        return AnalysisResult(
            file_path=code_file.path,
            functions=code_file.functions,
            classes=code_file.classes,
            complexity_score=complexity,
            issues=issues,
            lines_of_code=code_file.lines,
            comment_ratio=round(comment_ratio, 3),
        )

    def _check_functions(self, cf: CodeFile) -> list[Issue]:
        issues = []
        for func in cf.functions:
            # Too many arguments
            if len(func.args) > 5:
                issues.append(Issue(
                    file_path=cf.path, line=func.lineno, rule="too-many-args",
                    severity="warning",
                    message=f"Function '{func.name}' has {len(func.args)} parameters (max recommended: 5)",
                ))
            # Missing docstring (skip private methods)
            if not func.has_docstring and not func.name.startswith("_"):
                issues.append(Issue(
                    file_path=cf.path, line=func.lineno, rule="missing-docstring",
                    severity="info",
                    message=f"Function '{func.name}' is missing a docstring",
                ))
        return issues

    def _check_long_functions(self, cf: CodeFile) -> list[Issue]:
        issues = []
        for func in cf.functions:
            length = func.end_lineno - func.lineno + 1
            if length > 50:
                issues.append(Issue(
                    file_path=cf.path, line=func.lineno, rule="long-function",
                    severity="warning",
                    message=f"Function '{func.name}' is {length} lines long (max recommended: 50)",
                ))
        return issues

    def _check_bare_except(self, cf: CodeFile) -> list[Issue]:
        issues = []
        if not cf.content:
            return issues
        try:
            tree = ast.parse(cf.content)
        except SyntaxError:
            return issues
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                issues.append(Issue(
                    file_path=cf.path, line=node.lineno, rule="bare-except",
                    severity="warning",
                    message="Bare 'except:' clause — specify an exception type",
                ))
        return issues

    def _check_mutable_defaults(self, cf: CodeFile) -> list[Issue]:
        issues = []
        if not cf.content:
            return issues
        try:
            tree = ast.parse(cf.content)
        except SyntaxError:
            return issues
        mutable_types = (ast.List, ast.Dict, ast.Set)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for default in node.args.defaults + node.args.kw_defaults:
                    if default is not None and isinstance(default, mutable_types):
                        issues.append(Issue(
                            file_path=cf.path, line=node.lineno, rule="mutable-default",
                            severity="warning",
                            message=f"Function '{node.name}' uses a mutable default argument",
                        ))
                        break
        return issues

    def _check_unused_imports(self, cf: CodeFile) -> list[Issue]:
        issues = []
        if not cf.content or not cf.imports:
            return issues
        # Simple heuristic: check if imported name appears elsewhere in content
        try:
            tree = ast.parse(cf.content)
        except SyntaxError:
            return issues

        # Collect all names used in the file (excluding import statements)
        used_names: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                used_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                used_names.add(node.attr)

        for imp in cf.imports:
            # Get the short name (last part after dot)
            short_name = imp.split(".")[-1]
            if short_name == "*":
                continue
            # Check if it's an alias (import x as y)
            if short_name not in used_names:
                issues.append(Issue(
                    file_path=cf.path, line=1, rule="unused-import",
                    severity="info",
                    message=f"Import '{imp}' appears unused",
                ))
        return issues

    def _calc_complexity(self, cf: CodeFile) -> int:
        """Calculate a simple complexity score based on nesting depth and branching."""
        if not cf.content:
            return 0
        try:
            tree = ast.parse(cf.content)
        except SyntaxError:
            return 0

        score = 0
        branching = (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.ExceptHandler)
        for node in ast.walk(tree):
            if isinstance(node, branching):
                score += 1
            if isinstance(node, (ast.BoolOp, ast.Compare)):
                score += 1
        return score
