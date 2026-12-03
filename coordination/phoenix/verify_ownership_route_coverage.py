#!/usr/bin/env python3
"""Read-only coverage audit for pinned PR paths; never authorizes migration."""
from __future__ import annotations
import argparse, json, sys
from collections import Counter
from pathlib import Path
from typing import Any, Optional

_HEX_SHA1 = set("0123456789abcdef")
_ALLOWED_ROLES = frozenset({
    "PHX-MASTER", "PHX-CORE", "PHX-RENTAL", "PHX-PISONET",
    "PHX-HARDWARE", "PHX-QA", "PHX-RELEASE",
})

def valid_sha1(value: object) -> bool:
    return isinstance(value, str) and len(value) == 40 and all(char in _HEX_SHA1 for char in value)

def safe_path(value: object, prefix: bool = False) -> bool:
    if not isinstance(value,str) or not value or value.startswith("/") or "\\" in value: return False
    if any(ord(c)<32 or ord(c)==127 for c in value): return False
    candidate=value[:-1] if prefix and value.endswith("/") else value
    return bool(candidate) and all(x not in ("",".","..") for x in candidate.split("/"))

def verify(manifest: object, changed: object, *, source_head: Optional[str] = None,
           destination_head: Optional[str] = None) -> tuple[dict[str,Any],list[str]]:
    errors=[]
    if not isinstance(manifest,dict): return {},["manifest root must be an object"]
    if not isinstance(changed,list): return {},["changed paths must be an array"]
    raw=manifest.get("routes")
    if not isinstance(raw,list): return {},["manifest.routes must be an array"]
    routes=[]
    for i,r in enumerate(raw):
        if not isinstance(r,dict): errors.append(f"routes[{i}] must be an object"); continue
        role=r.get("role")
        if not isinstance(role,str) or role not in _ALLOWED_ROLES:
            errors.append(f"routes[{i}] role is not a registered Phoenix role")
            continue
        source = r.get("source")
        if source is None:
            if r.get("kind") != "coordination-only":
                errors.append(f"routes[{i}] source is missing")
                continue
        else:
            source_prefix = isinstance(source, str) and source.endswith("/")
            if not safe_path(source, source_prefix):
                errors.append(f"routes[{i}] source unsafe")
                continue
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
    source_status="NOT_CHECKED"
    destination_status="NOT_CHECKED"
    if source_head is not None:
        if not valid_sha1(source_head):
            source_status="INVALID_INPUT"; errors.append("source_head must be a 40-character lowercase SHA-1")
        elif not valid_sha1(manifest.get("source_ref")):
            source_status="INVALID_MANIFEST_PIN"; errors.append("manifest.source_ref is missing or is not a 40-character lowercase SHA-1")
        elif manifest["source_ref"] != source_head:
            source_status="DIFFERS"; errors.append(f"manifest.source_ref differs from live source head: pinned {manifest['source_ref']}, live {source_head}")
        else:
            source_status="MATCH"
    if destination_head is not None:
        if not valid_sha1(destination_head):
            destination_status="INVALID_INPUT"; errors.append("destination_head must be a 40-character lowercase SHA-1")
        elif not valid_sha1(manifest.get("destination_candidate_sha")):
            destination_status="INVALID_MANIFEST_PIN"; errors.append("manifest.destination_candidate_sha is missing or is not a 40-character lowercase SHA-1")
        elif manifest["destination_candidate_sha"] != destination_head:
            destination_status="DIFFERS"; errors.append(f"manifest.destination_candidate_sha differs from live destination PR head: pinned {manifest['destination_candidate_sha']}, live {destination_head}")
        else:
            destination_status="MATCH"
    summary={"schema":"phoenix/ownership-route-coverage-report/v1","manifest_status":manifest.get("status"),
      "route_count":len(raw),"eligible_route_count":len(routes),"changed_path_count":len(paths),
      "covered_count":len(covered),"uncovered_count":len(uncovered),"ambiguous_count":len(ambiguous),
      "coverage_percent":round(len(covered)/len(paths)*100,2) if paths else 100.0,
      "uncovered_by_top_level":dict(sorted(counts.items())),"uncovered_paths":sorted(uncovered),
      "ambiguous_paths":dict(sorted(ambiguous.items())),
      "manifest_source_ref":manifest.get("source_ref"),"live_source_head":source_head,"source_head_status":source_status,
      "manifest_destination_candidate_sha":manifest.get("destination_candidate_sha"),
      "live_destination_head":destination_head,"destination_head_status":destination_status,
      "migration_authorized":False,
      "note":"Route coverage and matching pins are not permission to copy, move, cherry-pick, stage, or release files."}
    if ambiguous: errors.append("one or more paths match multiple eligible routes")
    return summary,errors

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("manifest",type=Path); ap.add_argument("changed_paths",type=Path)
    ap.add_argument("--source-head",help="live source branch HEAD SHA; compares manifest.source_ref")
    ap.add_argument("--destination-head",help="live destination PR HEAD SHA; compares manifest.destination_candidate_sha")
    a=ap.parse_args(argv)
    try:
        m=json.loads(a.manifest.read_text(encoding="utf-8")); p=json.loads(a.changed_paths.read_text(encoding="utf-8"))
        if isinstance(p,dict) and isinstance(p.get("filenames"),list): p=p["filenames"]
    except (OSError,json.JSONDecodeError) as e:
        print(json.dumps({"error":str(e)},indent=2),file=sys.stderr); return 2
    s,e=verify(m,p,source_head=a.source_head,destination_head=a.destination_head); print(json.dumps({"summary":s,"errors":e},indent=2,sort_keys=True))
    return 2 if e and not s else (1 if e or s.get("uncovered_count") or s.get("ambiguous_count") else 0)
if __name__=="__main__": raise SystemExit(main())
