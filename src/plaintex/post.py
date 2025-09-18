from __future__ import annotations
import re

class TextPostProcessor:
    def remove_comments(self, s: str) -> str:
        return re.sub(r"(?<!\\)%.*", "", s)

    def remove_inline_math(self, s: str) -> str:
        s = re.sub(r"\$\$(?:.|\n)*?\$\$", "", s)
        s = re.sub(r"\\\[(?:.|\n)*?\\\]", "", s)
        s = re.sub(r"\\\((?:.|\n)*?\\\)", "", s)
        s = re.sub(r"(?<!\\)\$(?:(?!\n).)*?(?<!\\)\$", "", s)
        return s

    def apply_escapes(self, s: str) -> str:
        ESC = {r"\%": "%", r"\&": "&", r"\_": "_", r"\#": "#", r"\$": "$", r"\{": "{", r"\}": "}", r"\textbackslash{}": "\\"}
        for k, v in ESC.items():
            s = s.replace(k, v)
        s = s.replace("~", " ").replace("\\,", " ").replace("\\ ", " ")
        return s

    def normalize(self, s: str, normalize_whitespace: bool = True) -> str:
        # Preserve paragraph breaks (blank lines), collapse single newlines to spaces
        s = s.replace("{", "").replace("}", "")
        s = s.replace("\r\n", "\n").replace("\r", "\n")
        # Normalize 3+ blank lines to exactly two
        s = re.sub(r"\n\s*\n\s*\n+", "\n\n", s)
        # Mark paragraph breaks
        s = s.replace("\n\n", "«PARA»")
        # Collapse remaining single newlines into spaces
        s = s.replace("\n", " ")
        # Restore paragraph breaks
        s = s.replace("«PARA»", "\n\n")
        # Restore items
        s = s.replace("<item>", "\n - ")
        if normalize_whitespace:
            s = re.sub(r"[ \t]{2,}", " ", s)
        # Punctuation spacing
        s = re.sub(r"\s+([,.;:!?])", r"\1", s)
        s = re.sub(r"\)\s+(?=[,.;:!?])", r")", s)
        s = re.sub(r"\)(?=[^\s,.;:!?])", r") ", s)
        return s.strip()
