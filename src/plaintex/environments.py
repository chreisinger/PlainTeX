from __future__ import annotations
from typing import Set
import re

CAPTION_LABEL = {
    "figure": "Figure", "figure*": "Figure",
    "table": "Table", "table*": "Table",
    "algorithm": "Algorithm", "algorithm*": "Algorithm", "algorithm2e": "Algorithm",
    "equation": "Equation", "equation*": "Equation",
    "align": "Equation", "align*": "Equation", "alignat": "Equation", "alignat*": "Equation",
    "gather": "Equation", "gather*": "Equation", "multline": "Equation", "multline*": "Equation",
    "split": "Equation", "flalign": "Equation", "flalign*": "Equation",
    "eqnarray": "Equation", "eqnarray*": "Equation", "displaymath": "Equation", "math": "Equation",
}

DROP_ENVS: Set[str] = set(CAPTION_LABEL.keys()) | {
    "tikzpicture", "picture", "thebibliography", "tabular", "tabular*", "tabularx", "longtable",
}

UNWRAP_ENVS: Set[str] = {
    "document", "itemize", "enumerate", "description", "quote", "quotation", "verse",
    "center", "flushleft", "flushright", "minipage", "savequote"
}

class EnvironmentProcessor:
    def extract_caption(self, block: str) -> str:
        cap_re = re.compile(r"\\caption\s*(?:\[[^\]]*\]\s*)?\{", re.DOTALL)
        m = cap_re.search(block)
        if not m:
            return ""
        i = m.end() - 1
        depth, start = 0, None
        for pos in range(i, len(block)):
            ch = block[pos]
            if ch == "{":
                depth += 1
                if start is None:
                    start = pos + 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and start is not None:
                    return block[start:pos]
        return ""

    def extract_label(self, block: str) -> str:
        """Extracts the content of the first \label{...} in the block, or returns an empty string if not found."""
        label_re = re.compile(r"\\label\s*\{", re.DOTALL)
        m = label_re.search(block)
        if not m:
            return ""
        i = m.end() - 1
        depth, start = 0, None
        for pos in range(i, len(block)):
            ch = block[pos]
            if ch == "{":
                depth += 1
                if start is None:
                    start = pos + 1
            elif ch == "}":
                depth -= 1
                if depth == 0 and start is not None:
                    return block[start:pos]
        return ""

    def process(self, s: str) -> str:
        for env, label in sorted(CAPTION_LABEL.items(), key=lambda x: len(x[0]), reverse=True):
            pattern = re.compile(rf"\\begin\{{{re.escape(env)}\}}\s*(?:\[[^\]]*\]\s*)?(.*?)\\end\{{{re.escape(env)}\}}", re.DOTALL)
            while True:
                m = pattern.search(s)
                if not m: break
                block = m.group(1)
                cap = self.extract_caption(block)
                lab = self.extract_label(block)
                replacement = f"{label} [{lab}]: {cap}\n" if cap else ""
                s = s[:m.start()] + replacement + s[m.end():]
        for env in sorted(DROP_ENVS, key=len, reverse=True):
            pattern = re.compile(rf"\\begin\{{{re.escape(env)}\}}\s*(?:\[[^\]]*\]\s*)?.*?\\end\{{{re.escape(env)}\}}", re.DOTALL)
            s = pattern.sub("", s)
        for env in sorted(UNWRAP_ENVS, key=len, reverse=True):
            pattern = re.compile(rf"\\begin\{{{re.escape(env)}\}}\s*(?:\[[^\]]*\]\s*)?(.*?)\\end\{{{re.escape(env)}\}}", re.DOTALL)
            while True:
                m = pattern.search(s)
                if not m: break
                inner = m.group(1)
                s = s[:m.start()] + inner + s[m.end():]
        s = re.sub(r"\\item\b", "<item>", s)
        return s