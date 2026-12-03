import json, re, yaml
from pathlib import Path

METHODS = {"get", "post", "put", "delete", "patch", "head", "options"}

def load(p):
    t = Path(p).read_text(encoding="utf-8")
    return json.loads(t) if p.endswith(".json") else yaml.safe_load(t)

def match_key(path):                      # used only to detect duplicates
    path = re.sub(r"<(?:\w+:)?\w+>", "{}", path)
    path = re.sub(r"\{[^}]*\}", "{}", path)
    return path.rstrip("/") or "/"

def show(path):                           # <int:task_id> -> {task_id}
    return re.sub(r"<(?:\w+:)?(\w+)>", r"{\1}", path)

sources = [("code", load("docs/openapi.json")),
           ("traffic", load("docs/openapi-from-traffic.yml"))]

merged = {}
for src, spec in sources:
    for path, item in (spec.get("paths") or {}).items():
        for m, op in (item or {}).items():
            if m.lower() not in METHODS:
                continue
            op = op or {}
            e = merged.setdefault((match_key(path), m.lower()),
                                  {"path": show(path), "src": [], "params": {}, "op": {}})
            if src not in e["src"]:
                e["src"].append(src)
            if src == "code":
                e["path"] = show(path)    # prefer the names used in code
            for p in op.get("parameters") or []:
                # all path params share one slot so {id} and {task_id} don't duplicate
                pk = ("*", "path") if p.get("in") == "path" else (p.get("name"), p.get("in"))
                e["params"].setdefault(pk, p)
            if "requestBody" in op:
                e["op"].setdefault("requestBody", op["requestBody"])
            if "responses" in op:
                e["op"].setdefault("responses", op["responses"])

# ---- 1. single merged OpenAPI file ----
oas = {"openapi": "3.0.0",
       "info": {"title": "Task API (merged)", "version": "1.0"},
       "servers": [{"url": "http://127.0.0.1:5000"}], "paths": {}}
for (_, method), e in sorted(merged.items(), key=lambda x: (x[1]["path"], x[0][1])):
    op = dict(e["op"])
    op["parameters"] = list(e["params"].values())
    op.setdefault("responses", {"200": {"description": "OK"}})
    op["x-source"] = e["src"]
    oas["paths"].setdefault(e["path"], {})[method] = op
Path("docs/openapi-merged.json").write_text(json.dumps(oas, indent=2))

# ---- 2. one readable inventory table ----
rows = ["| Method | Path | Parameters | Found in |", "|---|---|---|---|"]
for (_, method), e in sorted(merged.items(), key=lambda x: (x[1]["path"], x[0][1])):
    params = ", ".join(f"{p.get('name')} ({p.get('in')})" for p in e["params"].values()) or "-"
    rows.append(f"| {method.upper()} | `{e['path']}` | {params} | {' + '.join(e['src'])} |")
Path("docs/api-inventory.md").write_text("\n".join(rows) + "\n")

# ---- 3. APIBOM as CycloneDX (services + endpoints) ----
base = "http://127.0.0.1:5000"
bom = {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
       "services": [{
           "bom-ref": "task-api", "name": "task-api",
           "endpoints": sorted({base + e["path"] for e in merged.values()}),
           "properties": [{"name": f"{m.upper()} {e['path']}", "value": "+".join(e["src"])}
                          for (_, m), e in sorted(merged.items(), key=lambda x: (x[1]["path"], x[0][1]))]}]}
Path("docs/apibom.cdx.json").write_text(json.dumps(bom, indent=2))

# ---- findings ----
for (_, m), e in merged.items():
    if e["src"] == ["code"]:
        print("CODE ONLY (unused or untested):", m.upper(), e["path"])
    elif e["src"] == ["traffic"]:
        print("TRAFFIC ONLY (shadow API?):", m.upper(), e["path"])
print("Total unique endpoints:", len(merged))