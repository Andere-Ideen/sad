#!/usr/bin/env python3
"""SAD: System Architecture & Dependencies.

Usage:
  python3 tool/sad.py check <system>.sad.yaml [--repos DIR ...]   # check only
  python3 tool/sad.py build <system>.sad.yaml [--repos DIR ...]   # check, then write <system>.sad.html
With --repos, warns about src files that no longer exist in those repos.
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
STATUS = ["running", "optional", "off", "planned"]
KINDS = ["direct", "via", "files", "hairpin"]
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def check(d, repos):
    errors, warns = [], []
    parts = d.get("parts", [])
    links = d.get("links", [])
    ids = [p["id"] for p in parts] + [g["id"] for g in d.get("groups", [])]
    pid = set(ids)
    cols = {c["id"] for c in d.get("columns", [])}
    owners = set(d.get("owners", {}))
    lid = [l["id"] for l in links]
    for dup in {i for i in ids + lid if (ids + lid).count(i) > 1}:
        errors.append(f"duplicate id: {dup}")
    used = set()
    pkeys = {"id", "name", "sub", "owner", "column", "order", "group", "pills", "lines", "what", "code", "address", "ports", "runs", "status", "src", "pos"}
    lkeys = {"id", "from", "to", "how", "what", "auth", "when", "kind", "public", "status", "src", "via"}
    for k in ("title", "summary", "date", "commits"):
        if not d.get("meta", {}).get(k):
            errors.append(f"meta.{k} missing")
    for k in ("owners", "columns", "parts", "links"):
        if not d.get(k):
            errors.append(f"{k} missing or empty")
    preq = {"id", "name", "owner", "column", "what", "src"}
    lreq = {"id", "from", "to", "how", "what", "when", "src"}
    for item, keys, req in [(p, pkeys, preq) for p in parts] + [(l, lkeys, lreq) for l in links]:
        extra = set(item) - keys
        if extra:  # usually an unquoted comma in a {flow: mapping}
            errors.append(f"{item.get('id')}: unknown keys {sorted(map(str, extra))} (quote values with commas)")
        missing = req - set(item)
        if missing:
            errors.append(f"{item.get('id')}: missing {sorted(missing)}")
        st = item.get("status", "running")
        if st is False:
            errors.append(f"{item.get('id')}: status is false: write status: \"off\" in quotes")
        elif st not in STATUS:
            errors.append(f"{item.get('id')}: status must be one of {STATUS}")
        if item.get("id") and not ID.match(str(item["id"])):
            errors.append(f"{item['id']}: id must be kebab-case")
    for l in links:
        if l.get("kind", "direct") not in KINDS:
            errors.append(f"link {l['id']}: kind must be one of {KINDS}")
    for p in parts:
        if p.get("column") not in cols:
            errors.append(f"part {p['id']}: unknown column {p.get('column')}")
        if p.get("owner") not in owners:
            errors.append(f"part {p['id']}: unknown owner {p.get('owner')}")
        if not p.get("src"):
            errors.append(f"part {p['id']}: no src")
    for l in links:
        for end in ("from", "to"):
            if l.get(end) not in pid:
                errors.append(f"link {l['id']}: unknown {end} {l.get(end)}")
        used.update([l.get("from"), l.get("to")])
        if not l.get("src"):
            errors.append(f"link {l['id']}: no src")
    for p in parts:
        if p["id"] not in used:
            errors.append(f"part {p['id']}: has no links")
    lset = set(lid)
    for f in d.get("flows", []):
        for s in f["steps"]:
            if s[0] not in lset:
                errors.append(f"flow {f['id']}: unknown link {s[0]}")
    for sq in d.get("sequences", []):
        for s in sq["steps"]:
            if s.get("link") and s["link"] not in lset:
                errors.append(f"sequence {sq['name']}: unknown link {s['link']}")
    if repos:
        for item in parts + links:
            for s in item.get("src", []):
                path = s.split(":")[0]
                if not any(os.path.exists(os.path.join(r, path)) for r in repos):
                    warns.append(f"{item['id']}: src not found: {path}")
    return errors, warns


def main():
    args = sys.argv[1:]
    if len(args) < 2 or args[0] not in ("check", "build"):
        print(__doc__)
        sys.exit(2)
    cmd, src, rest = args[0], args[1], args[2:]
    repos = rest[rest.index("--repos") + 1:] if "--repos" in rest else []
    if not src.endswith(".sad.yaml"):
        print("error: file must end with .sad.yaml")
        sys.exit(1)
    d = yaml.safe_load(open(src, encoding="utf-8"))
    errors, warns = check(d, repos)
    for w in warns:
        print("warn:", w)
    for e in errors:
        print("error:", e)
    if errors:
        sys.exit(1)
    summary = f"{len(d['parts'])} parts, {len(d['links'])} links, {len(d.get('flows', []))} flows"
    if cmd == "check":
        print(f"ok: {summary}")
        return
    tpl = open(os.path.join(HERE, "sad-render.html"), encoding="utf-8").read()
    data = json.dumps(d, ensure_ascii=False, default=str).replace("</", "<\\/")
    out = tpl.replace("/*DATA*/null", data).replace("{{TITLE}}", d["meta"]["title"])
    dst = src[: -len(".sad.yaml")] + ".sad.html"
    open(dst, "w", encoding="utf-8").write(out)
    print(f"ok: {summary} -> {dst}")


if __name__ == "__main__":
    main()
