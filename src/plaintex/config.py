from __future__ import annotations
from pydantic import BaseModel, Field
from typing import List

class CleanerConfig(BaseModel):
    root_dir: str = Field(".", description="Root of the LaTeX project")
    folders: List[str] = Field(default_factory=lambda: ["."], description="Folders under root_dir to scan")
    include_glob: List[str] = Field(default_factory=lambda: ["**/*.tex"], description="Glob patterns to include")
    extra_extensions: List[str] = Field(default_factory=lambda: [".tex"], description="Extra file extensions")
    output_json: str = Field("", description="Write JSON here when provided; else print human-readable output")
    normalize_whitespace: bool = True