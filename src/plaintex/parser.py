
from __future__ import annotations
from typing import List, Tuple, Set
import re
from .citations import CitationManager

HEADER_LABELS = {
    "part": "Part",
    "chapter": "Chapter",
    "section": "Section",
    "subsection": "Subsection",
    "subsubsection": "Subsubsection",
    "paragraph": "Paragraph",
    "subparagraph": "Subparagraph",
}

DROP_ARG_COMMANDS: Set[str] = {
    "ref", "eqref", "autoref", "cref", "Cref", "label",
    "documentclass", "usepackage", "RequirePackage",
    "newcommand", "renewcommand", "providecommand",
    "includegraphics", "include", "input", "bibliography", "bibliographystyle", "addbibresource",
}

GLOSSARY_COMMANDS = {"gls", "Gls", "glspl", "Glspl", "acrshort", "acrlong", "acrfull"}
Q_COMMANDS = {"qauthor"}
CITE_COMMANDS = {"cite", "citep", "citet", "Cite", "Citep", "Citet", "textcite", "footcite"}

class CommandParser:
    def __init__(self, citations: CitationManager) -> None:
        self.citations = citations

    def _consume_ws(self, s: str, i: int) -> int:
        while i < len(s) and s[i].isspace():
            i += 1
        return i

    def _consume_optional(self, s: str, i: int) -> int:
        if i < len(s) and s[i] == "[":
            depth = 1; i += 1
            while i < len(s) and depth > 0:
                if s[i] == "[": depth += 1
                elif s[i] == "]": depth -= 1
                i += 1
        return i

    def _consume_brace_raw(self, s: str, i: int):
        i = self._consume_ws(s, i)
        if i >= len(s) or s[i] != "{":
            return i, ""
        depth = 1; i += 1; start = i
        while i < len(s) and depth > 0:
            if s[i] == "{":
                depth += 1
            elif s[i] == "}":
                depth -= 1
            i += 1
        content = s[start:i-1] if depth == 0 else s[start:i]
        return i, content

    def _consume_brace_clean(self, s: str, i: int):
        i, raw = self._consume_brace_raw(s, i)
        inner = self.strip_commands(s=raw, collect_citations=False)
        return i, inner

    def strip_commands(self, s: str, collect_citations: bool = True) -> str:
        out: List[str] = []
        i = 0; L = len(s)
        while i < L:
            c = s[i]
            if c == "\\":
                j = i + 1
                while j < L and (s[j].isalpha() or s[j] in "@"):
                    j += 1
                cmd = s[i+1:j]
                if j < L and s[j] == "*": j += 1
                k = self._consume_ws(s, j)
                while True:
                    k = self._consume_ws(s, k)
                    if k < L and s[k] == "[":
                        k = self._consume_optional(s, k)
                    else:
                        break

                # Drop arg-only commands
                if cmd in DROP_ARG_COMMANDS:
                    m = k
                    while True:
                        m = self._consume_ws(s, m)
                        if m < L and s[m] == "{":
                            m, _ = self._consume_brace_raw(s, m)
                        else:
                            break
                    i = m; continue

                # Headers -> two newlines after
                if cmd in HEADER_LABELS:
                    m = k; m = self._consume_ws(s, m)
                    title = ""
                    if m < L and s[m] == "{":
                        m, title = self._consume_brace_clean(s, m)
                    out.append(f"{HEADER_LABELS[cmd]}: {title}\n\n")
                    i = m; continue

                # Footnotes
                if cmd in {"footnote", "footnote*"}:
                    m = k; content = ""
                    if m < L and s[m] == "{":
                        m, content = self._consume_brace_clean(s, m)
                    out.append(f" ({content}) ")
                    i = m; continue

                # Citations
                if collect_citations and cmd in CITE_COMMANDS:
                    m = k; nums = []
                    if m < L and s[m] == "{":
                        m, keys_raw = self._consume_brace_raw(s, m)
                        for key in keys_raw.split(","):
                            key = key.strip()
                            if key:
                                nums.append(self.citations.assign(key))
                    if nums:
                        out.append("[" + ",".join(str(n) for n in nums) + "]")
                    i = m; continue

                # Glossary-like
                if cmd in GLOSSARY_COMMANDS:
                    m = k; kept = []
                    while True:
                        m = self._consume_ws(s, m)
                        if m < L and s[m] == "{":
                            m, arg = self._consume_brace_clean(s, m)
                            kept.append(arg)
                        else:
                            break
                    if kept:
                        out.append(" ".join(kept) + " ")
                        i = m; continue
                    i = m; continue

                # Q-like commands
                if cmd in Q_COMMANDS:
                    m = k; content = ""
                    if m < L and s[m] == "{":
                        m, content = self._consume_brace_clean(s, m)
                    out.append(f'{content}')
                    i = m; continue

                # Generic commands: keep brace args
                m = k; kept = []
                while True:
                    m = self._consume_ws(s, m)
                    if m < L and s[m] == "{":
                        m, arg = self._consume_brace_clean(s, m)
                        kept.append(arg)
                    else:
                        break
                if kept:
                    out.append(" ".join(kept))
                    i = m; continue
                i = m; continue
            else:
                out.append(c); i += 1
        return "".join(out)
