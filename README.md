# PlainTeX v0.5.1

A simple command line tool to extract plain text from tex files.

## Install

```bash
pip install -e .
```

## Run

```bash
# JSON mode
python -m latex_cleaner.cli root_dir=/path/to/latex folders='["chapters","appendix"]' output_json=clean.json

# Human-readable mode
python -m latex_cleaner.cli root_dir=/path/to/latex folders='["chapters","appendix"]'
```
