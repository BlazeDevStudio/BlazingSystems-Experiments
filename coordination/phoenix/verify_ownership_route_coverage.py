#!/usr/bin/env python3
"""Read-only coverage audit for pinned PR paths; never authorizes migration."""
from __future__ import annotations
import argparse, json, sys
from collections import Counter
from pathlib import Path
from typing import Any

def safe_path(value: object, prefix: bool = False) -> bool:
    if not isinstance(value,str) or not value or value.startswith("/") or "\\" in value: return False
    if any(ord(c)<32 or ord(c)==127 for c in value): return False
    candidate=value[:-1] if prefix and value.endswith("/") else value
    return bool(candidate) and all(x not in ("",".","..") for x in candidate.split("/"))

def verify(manifest: object, changed: object) -> tuple[dict[str,Any],list[str]]:
    errors=[]
    if not isinstance(manifest,dict): return {},["manifest root must be an object"]
    if not isinstance(changed,list): return {},["changed paths must be an array"]
    raw=manifest.get("routes")
    if not isinstance(raw,list): return {},["manifest.routes must be an array"]
    routes=[]
    for i,r in enumerate(raw):
        if not isinstance(r,dict): errors.append(f"routes[{i}] must be an object"); continue
        t=r.get("target")
        if t is None or t=="": continue
        if not safe_path(t,True): errors.append(f"routes[{i}] target unsafe"); continue
        if r.get("kind")=="manual-file-mapping-required" or r.get("copy_permitted") is False: continue
        routes.append(r)
    paths=[]; seen=set()
    for i,p in enumerate(changed):
        if not safe_path(p): errors.append(f"changed_paths[{i}] unsafe"); continue
        if p in seen: errors.append(f"duplicate path: {p}"); continue
        seen.add(p); paths.append(p)
    covered=[]; uncovered=[]; ambiguous={}
    for p in paths:
        roles=[str(r.get("role","UNASSIGNED")) for r in routes if (p.startswith(r["target"]) if r["target"].endswith("/") else p==r["target"])]
        if not roles: uncovered.append(p)
        else:
            covered.append({"path":p,"roles":roles})
            if len(roles)>1: ambiguous[p]=roles
    counts=Counter(p.split("/",1)[0] if "/" in p else "<root>" for p in uncovered)
    summary={"schema":"phoenix/ownership-route-coverage-report/v1","manifest_status":manifest.get("status"),
      "route_count":len(raw),"eligible_route_count":len(routes),"changed_path_count":len(paths),
      "covered_count":len(covered),"uncovered_count":len(uncovered),"ambiguous_count":len(ambiguous),
      "coverage_percent":round(len(covered)/len(paths)*100,2) if paths else 100.0,
      "uncovered_by_top_level":dict(sorted(counts.items())),"uncovered_paths":sorted(uncovered),
      "ambiguous_paths":dict(sorted(ambiguous.items())),"migration_authorized":False,
      "note":"Route coverage is not permission to copy, move, cherry-pick, stage, or release files."}
    if ambiguous: errors.append("one or more paths match multiple eligible routes")
    return summary,errors

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("manifest",type=Path); ap.add_argument("changed_paths",type=Path); a=ap.parse_args(argv)
    try:
        m=json.loads(a.manifest.read_text(encoding="utf-8")); p=json.loads(a.changed_paths.read_text(encoding="utf-8"))
        if isinstance(p,dict) and isinstance(p.get("filenames"),list): p=p["filenames"]
    except (OSError,json.JSONDecodeError) as e:
        print(json.dumps({"error":str(e)},indent=2),file=sys.stderr); return 2
    s,e=verify(m,p); print(json.dumps({"summary":s,"errors":e},indent=2,sort_keys=True))
    return 2 if e and not s else (1 if e or s.get("uncovered_count") or s.get("ambiguous_count") else 0)
if __name__=="__main__": raise SystemExit(main())
