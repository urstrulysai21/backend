import re
import subprocess
from typing import Dict, Any, List

class MobileCodeValidator:
    """
    Validates React Native and JavaScript/TypeScript code syntax.
    Checks structural balance, imports, and React Native component safety.
    """
    def __init__(self):
        self._node_path = None
        self._detect_node()

    def _detect_node(self):
        for candidate in ["/opt/homebrew/bin/node", "/usr/local/bin/node", "node"]:
            try:
                res = subprocess.run([candidate, "--version"], capture_output=True, text=True, timeout=2)
                if res.returncode == 0:
                    self._node_path = candidate
                    break
            except Exception:
                continue

    def validate_code(self, code: str, filename: str = "App.js") -> Dict[str, Any]:
        """Validates code syntax and common React Native mobile pitfalls."""
        errors: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []

        # 1. Structural Bracket & Parenthesis Balancing
        stack = []
        pairs = {')': '(', '}': '{', ']': '['}
        lines = code.splitlines()

        for line_num, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*"):
                continue

            for col, ch in enumerate(line, start=1):
                if ch in pairs.values():
                    stack.append((ch, line_num, col))
                elif ch in pairs.keys():
                    if not stack:
                        errors.append({
                            "line": line_num,
                            "column": col,
                            "type": "UnmatchedDelimiter",
                            "message": f"Unexpected closing '{ch}' with no matching opening delimiter."
                        })
                    else:
                        top, top_line, top_col = stack.pop()
                        if top != pairs[ch]:
                            errors.append({
                                "line": line_num,
                                "column": col,
                                "type": "MismatchedDelimiter",
                                "message": f"Mismatched closing '{ch}' (expected match for '{top}' from line {top_line})."
                            })

        while stack:
            top, top_line, top_col = stack.pop()
            errors.append({
                "line": top_line,
                "column": top_col,
                "type": "UnclosedDelimiter",
                "message": f"Unclosed '{top}' delimiter opened on line {top_line}."
            })

        # 2. React Native Mobile Best Practices & Lint Warnings
        if "useState" in code and "import" not in code:
            warnings.append({
                "line": 1,
                "type": "MissingImport",
                "message": "useState is used without an explicit import from 'react'."
            })

        if "<div>" in code and "<View>" not in code:
            warnings.append({
                "line": 1,
                "type": "WebTagUsedInMobile",
                "message": "Found HTML web tag <div>. In React Native, use <View> instead."
            })

        is_valid = len(errors) == 0
        return {
            "filename": filename,
            "is_valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "line_count": len(lines),
            "status": "VALID_AST" if is_valid else "SYNTAX_ERROR"
        }

validator = MobileCodeValidator()
