#!/usr/bin/env python3
"""Assemble data.json (lu par index.html sur GitHub Pages) à partir des documents de la base de l'artefact « aFRR Suisse 1 MW ».

usage : python3 -I tools/build_data.py --src DOSSIER --out data.json
Les documents sec du dossier sec/ à côté de --out (poussés par la tâche « énergie à la seconde ») priment sur l'export.
DOSSIER contient un sous-dossier par collection (meta, months, weekly, weeklyHist, market, sec), avec les documents
exportés (un fichier JSON par document, éventuellement enveloppé {id, data, version}, une liste de documents, ou une
réponse d'outil [{type, text}] ou JSON lines). Le nom du fichier sert d'id quand le document n'en porte pas.
S'arrête sans rien écrire si meta/status ou months manquent."""
import argparse, glob, json, os, re, sys

COLLS = ("meta", "months", "weekly", "weeklyHist", "market", "sec")
META = {"id", "data", "version", "updatedAt", "createdAt", "exists", "tooLarge", "path"}


def parse(txt):
    txt = txt.strip()
    i = txt.rfind("\n\n(captured at origin")
    if i > 0:
        txt = txt[:i]
    try:
        o = json.loads(txt)
    except ValueError:
        o = []
        for line in txt.splitlines():
            line = line.strip()
            if line.startswith("{"):
                try:
                    o.append(json.loads(line))
                except ValueError:
                    pass
        return o
    if isinstance(o, list) and o and isinstance(o[0], dict) and o[0].get("type") == "text" and "text" in o[0]:
        return parse("\n".join(x.get("text", "") for x in o))
    while isinstance(o, str):
        o = parse(o)
    return o


def docs_from(obj, fallback_id):
    if isinstance(obj, list):
        for x in obj:
            yield from docs_from(x, None)
        return
    if not isinstance(obj, dict):
        return
    for k in ("documents", "docs", "items"):
        if isinstance(obj.get(k), list):
            yield from docs_from(obj[k], None)
            return
    if "data" in obj and set(obj) <= META:
        if obj.get("data") is None:
            return
        did = obj.get("id") or (obj.get("path") or "").split("/")[-1] or fallback_id
        if did:
            yield did, obj["data"]
        return
    if fallback_id and not ({"count", "nextCursor"} & set(obj)):
        yield fallback_id, obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sec-dir", default=None, help="dossier des documents sec poussés par la tâche « énergie à la seconde » (défaut : sec/ à côté de --out)")
    a = ap.parse_args()
    D = {}
    for c in COLLS:
        D[c] = {}
        for f in sorted(glob.glob(os.path.join(a.src, c, "**", "*"), recursive=True)):
            if not os.path.isfile(f):
                continue
            fid = os.path.splitext(os.path.basename(f))[0]
            try:
                obj = parse(open(f, encoding="utf-8").read())
            except Exception as e:
                sys.exit("lecture impossible : %s (%s)" % (f, e))
            for did, data in docs_from(obj, fid):
                D[c][did] = data
    # Les documents sec (souvent > 100 Ko) sont poussés tels quels dans sec/<mois>.json par la tâche de 19 h 47 ;
    # ils priment sur l'export, qui ne peut pas toujours les recopier en entier.
    sec_dir = a.sec_dir or os.path.join(os.path.dirname(os.path.abspath(a.out)), "sec")
    for f in sorted(glob.glob(os.path.join(sec_dir, "*.json"))):
        fid = os.path.splitext(os.path.basename(f))[0]
        try:
            obj = parse(open(f, encoding="utf-8").read())
        except Exception as e:
            sys.exit("lecture impossible : %s (%s)" % (f, e))
        for did, data in docs_from(obj, fid):
            if re.match(r"^\d{4}-\d\d$", str(did)):
                D["sec"][did] = data
    if "status" not in D["meta"]:
        sys.exit("meta/status manquant : rien écrit")
    months = {k: v for k, v in D["months"].items() if re.match(r"^\d{4}-\d\d$", k) and isinstance(v, dict)}
    if not months:
        sys.exit("aucun document months : rien écrit")
    D["months"] = months
    D["sec"] = {k: v for k, v in D["sec"].items() if re.match(r"^\d{4}-\d\d$", k) and isinstance(v, dict)}
    D["weekly"] = {k: v for k, v in D["weekly"].items() if isinstance(v, dict) and v.get("kw")}
    D = {"meta": {"status": D["meta"]["status"]}, **{c: D[c] for c in COLLS if c != "meta" and D[c]}}
    tmp = a.out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(D, fh, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, a.out)
    days = sorted(d for m in months.values() for d in m if re.match(r"^\d{4}-\d\d-\d\d$", d))
    secd = sorted(d for m in D.get("sec", {}).values() for d in m if re.match(r"^\d{4}-\d\d-\d\d$", d))
    print(json.dumps({"bytes": os.path.getsize(a.out), "docs": {c: len(D.get(c, {})) for c in COLLS},
                      "months_last_day": days[-1] if days else None, "sec_last_day": secd[-1] if secd else None,
                      "updatedAt": D["meta"]["status"].get("updatedAt")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
