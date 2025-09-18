from __future__ import annotations
from pathlib import Path
from typing import Dict, Optional
import json

from .config import CleanerConfig
from .citations import CitationManager
from .environments import EnvironmentProcessor
from .parser import CommandParser
from .post import TextPostProcessor
from .io import ProjectWalker

class LaTeXCleaner:
    def __init__(self, config: CleanerConfig, citations: Optional[CitationManager] = None) -> None:
        self.config = config
        self.citations = citations or CitationManager()
        self.env = EnvironmentProcessor()
        self.parser = CommandParser(self.citations)
        self.post = TextPostProcessor()

    def clean_text(self, raw: str) -> str:
        s = self.post.remove_comments(raw)
        s = self.env.process(s)
        s = self.post.remove_inline_math(s)
        s = self.post.apply_escapes(s)
        s = self.parser.strip_commands(s, collect_citations=True)
        s = self.post.normalize(s, normalize_whitespace=self.config.normalize_whitespace)
        return s

    def extract_project_texts(self) -> Dict[str, str]:
        files = ProjectWalker.find_files(Path(self.config.root_dir), self.config.folders,
                                         self.config.include_glob, self.config.extra_extensions)
        result: Dict[str, str] = {}
        for f in files:
            try:
                raw = f.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            cleaned = self.clean_text(raw)
            key = str(f.relative_to(Path(self.config.root_dir).resolve()))
            result[key] = cleaned
        return result

    @staticmethod
    def to_json(data) -> str:
        return json.dumps(data, ensure_ascii=False, indent=2)