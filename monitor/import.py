"""Convert a recorded results CSV into a native replay, offline."""
import csv,json,sys
from pathlib import Path
from analysis_run import build
with open(sys.argv[1],encoding='utf-8-sig',newline='') as source:
    rows=list(csv.DictReader(source))
file=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).resolve().parents[1]/'bridge/prices.json'
models=build(rows,json.loads(file.read_text()))
Path(sys.argv[2] if len(sys.argv)>2 else "run.json").write_text(json.dumps(models,ensure_ascii=False))
