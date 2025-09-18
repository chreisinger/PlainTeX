from __future__ import annotations
from pathlib import Path
from typing import Iterable, List

class ProjectWalker:
    @staticmethod
    def find_files(root_dir: Path, folders: Iterable[str], include_glob: Iterable[str], extra_exts: Iterable[str]) -> List[Path]:
        root_dir = root_dir.resolve()
        exts = {e.lower() for e in extra_exts}
        found: List[Path] = []
        for folder in folders:
            base = (root_dir / folder).resolve()
            if not base.exists():
                continue
            for pattern in include_glob:
                for p in base.glob(pattern):
                    if p.is_file() and (p.suffix.lower() in exts or any(p.match(glob) for glob in include_glob)):
                        found.append(p)
        seen = set(); unique: List[Path] = []
        for p in found:
            if p not in seen:
                unique.append(p); seen.add(p)
        return unique