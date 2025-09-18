from __future__ import annotations
from pathlib import Path
import hydra
from omegaconf import DictConfig
from .config import CleanerConfig
from .citations import CitationManager
from .cleaner import LaTeXCleaner

@hydra.main(version_base=None, config_path='../../conf', config_name='config')
def _entry(cfg: DictConfig) -> None:
    conf = CleanerConfig.model_validate(dict(cfg))
    citations = CitationManager()
    cleaner = LaTeXCleaner(conf, citations)

    files_map = cleaner.extract_project_texts()
    files_map, sorted_citations = citations.renumber_alphabetically(files_map)

    if conf.output_json:
        payload = {"files": files_map, "citations": sorted_citations}
        out = Path(conf.output_json)
        out.write_text(LaTeXCleaner.to_json(payload), encoding="utf-8")
        print(f"Wrote {len(files_map)} file(s) to {out}")
    else:
        for path, text in files_map.items():
            print(f"\nFilename: {path}\n\n{text}\n")
        print("References\n")
        for key, num in sorted(sorted_citations.items(), key=lambda kv: kv[1]):
            print(f"[{num}] {key}")

def main() -> None:
    _entry()

if __name__ == "__main__":
    main()