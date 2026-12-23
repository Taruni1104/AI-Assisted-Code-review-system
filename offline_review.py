"""Small, deterministic Python review checks; never executes submitted code."""
import ast
from dataclasses import dataclass

@dataclass(frozen=True)
class Finding:
    line: int
    category: str
    message: str

def review_python(source: str) -> list[Finding]:
    """Find syntax errors and explicit code patterns. Not a full security scan."""
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return [Finding(error.lineno or 1, "Syntax", error.msg)]

    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            hits.append(Finding(node.lineno, "Error handling", "Avoid bare except; catch expected exception types."))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defaults = node.args.defaults + [v for v in node.args.kw_defaults if v is not None]
            for default in defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    hits.append(Finding(default.lineno, "Correctness", "Mutable default arguments are shared across calls; use None and initialize inside the function."))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
            hits.append(Finding(node.lineno, "Safety", f"Review use of {node.func.id}; avoid executing untrusted input."))
        if isinstance(node, ast.ImportFrom) and any(alias.name == "*" for alias in node.names):
            hits.append(Finding(node.lineno, "Readability", "Prefer explicit imports instead of wildcard imports."))
    return sorted(hits, key=lambda f: (f.line, f.category, f.message))
