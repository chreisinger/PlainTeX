from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Tuple
import re

@dataclass
class CitationManager:
    _key_to_num: Dict[str, int] = field(default_factory=dict)
    _next: int = 1

    def assign(self, key: str) -> int:
        if key not in self._key_to_num:
            self._key_to_num[key] = self._next
            self._next += 1
        return self._key_to_num[key]

    def map(self) -> Dict[str, int]:
        return dict(self._key_to_num)

    def renumber_alphabetically(self, files_map: Dict[str, str]) -> Tuple[Dict[str, str], Dict[str, int]]:
        """Sort keys A->Z, reassign 1..N, and update texts safely by [num]->[C:key]->[newnum]."""
        sorted_keys = sorted(self._key_to_num.keys(), key=lambda k: k.lower())
        new_numbers = {k: i + 1 for i, k in enumerate(sorted_keys)}
        old_num_to_key = {num: key for key, num in self._key_to_num.items()}

        cite_pattern = re.compile(r"\[(\d+(?:,\d+)*)\]")
        new_files_map: Dict[str, str] = {}

        for path, text in files_map.items():
            def to_placeholders(m):
                nums = m.group(1).split(",")
                keys = []
                for n in nums:
                    k = old_num_to_key.get(int(n))
                    keys.append(f"[C:{k}]" if k is not None else "[C:UNKNOWN]")
                return "[" + ",".join(keys) + "]"

            tmp = cite_pattern.sub(to_placeholders, text)
            tmp = re.sub(r"\[C:([^\]]+)\]", lambda m: str(new_numbers.get(m.group(1), 0)), tmp)
            tmp = re.sub(r"\[(\d+(?:,\d+)*)\]", lambda m: "[" + ",".join(part for part in m.group(1).split(",")) + "]", tmp)
            new_files_map[path] = tmp

        self._key_to_num = new_numbers
        self._next = len(new_numbers) + 1
        return new_files_map, new_numbers