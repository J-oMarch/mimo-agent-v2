"""ScannerAgent — AST-based Python code scanning."""

from __future__ import annotations

import ast
from pathlib import Path

from code_reviewer.models import ClassInfo, CodeFile, FunctionInfo


class ScannerAgent:
    """Scans Python files and extracts structural metadata via AST parsing."""

    def scan_path(self, path: str) -> list[CodeFile]:
        """Scan a file or directory, returning CodeFile objects for each .py file."""
        target = Path(path)
        if target.is_file():
            return [self._scan_file(target)]
        if target.is_dir():
            files = sorted(target.rglob("*.py"))
            return [self._scan_file(f) for f in files if not self._should_skip(f)]
        return []

    def _should_skip(self, path: Path) -> bool:
        parts = path.parts
        return any(p in parts for p in ("__pycache__", ".venv", "venv", "node_modules", ".git"))

    def _scan_file(self, filepath: Path) -> CodeFile:
        try:
            content = filepath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return CodeFile(
                path=str(filepath), content="", lines=0,
                functions=[], classes=[], imports=[], comment_lines=0,
                parse_error="Cannot read file",
            )

        lines = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
        comment_lines = self._count_comments(content)

        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            return CodeFile(
                path=str(filepath), content=content, lines=lines,
                functions=[], classes=[], imports=[], comment_lines=comment_lines,
                parse_error=f"SyntaxError at line {e.lineno}: {e.msg}",
            )

        functions = self._extract_functions(tree)
        classes = self._extract_classes(tree)
        imports = self._extract_imports(tree)

        return CodeFile(
            path=str(filepath), content=content, lines=lines,
            functions=functions, classes=classes, imports=imports,
            comment_lines=comment_lines, parse_error=None,
        )

    def _count_comments(self, content: str) -> int:
        count = 0
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("#"):
                count += 1
        return count

    def _extract_functions(self, tree: ast.Module) -> list[FunctionInfo]:
        functions = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(FunctionInfo(
                    name=node.name,
                    lineno=node.lineno,
                    end_lineno=getattr(node, "end_lineno", node.lineno),
                    args=[a.arg for a in node.args.args],
                    has_docstring=self._has_docstring(node),
                    decorators=[self._decorator_name(d) for d in node.decorator_list],
                ))
        return functions

    def _extract_classes(self, tree: ast.Module) -> list[ClassInfo]:
        classes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = [
                    f for f in self._extract_functions(ast.Module(body=node.body, type_ignores=[]))
                ]
                classes.append(ClassInfo(
                    name=node.name,
                    lineno=node.lineno,
                    end_lineno=getattr(node, "end_lineno", node.lineno),
                    methods=methods,
                    has_docstring=self._has_docstring(node),
                    bases=[self._node_to_name(b) for b in node.bases],
                ))
        return classes

    def _extract_imports(self, tree: ast.Module) -> list[str]:
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")
        return imports

    def _has_docstring(self, node: ast.AST) -> bool:
        body = getattr(node, "body", [])
        if body and isinstance(body[0], ast.Expr):
            if isinstance(body[0].value, ast.Constant):
                return True
        return False

    def _decorator_name(self, node: ast.expr) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return f"{self._node_to_name(node.value)}.{node.attr}"
        if isinstance(node, ast.Call):
            return self._decorator_name(node.func)
        return "unknown"

    def _node_to_name(self, node: ast.expr) -> str:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            return f"{self._node_to_name(node.value)}.{node.attr}"
        return "unknown"
