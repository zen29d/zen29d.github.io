#!/usr/bin/env python3
"""Rank one Patch Tuesday month from Microsoft's public CVRF API.

    python pt_rank.py 2026-Dec            # top 25, max 3 per component, then the watch list
    python pt_rank.py 2026-Dec --top 40 --cap 0 --csv dec.csv

A working concept, not a product: standard library only, one month at a time, no history.
Tiers:
  must      Microsoft says exploited at release, or publicly disclosed
  headline  unauthenticated network RCE (the CVSS 9.8 shape) in a network-facing service, whatever its score
  top       the best --top by score, at most --cap per component (0 = no cap; shared with headline)
  watch     the next --watch by score: re-check these when a PoC, KEV entry or write-up appears
  rest      everything else
"""
import argparse
import csv
import json
import re
import sys
import urllib.request

API = "https://api.msrc.microsoft.com/cvrf/v3.0/cvrf/{month}"

# Components that usually sit on the network edge. Extend it with whatever faces the internet in YOUR estate.
EDGE = re.compile(r"sharepoint|exchange|\biis\b|http\.sys|remote desktop|dns server|smb|ldap|"
                  r"routing and remote|kerberos|netlogon|ntlm|quic|tcp/ip|dhcp server|openssh", re.I)
HEADLINE = ("AV:N", "AC:L", "PR:N", "UI:N", "C:H", "I:H")
IMPACT = {"Remote Code Execution": 1.0, "Elevation of Privilege": 0.6,
          "Security Feature Bypass": 0.6, "Spoofing": 0.5}


def note(vuln, note_type):
    """CVRF notes: type 6 = Customer Action Required, 7 = component tag, 8 = assigning CNA."""
    return next(((n.get("Value") or "").strip() for n in vuln.get("Notes", []) if n.get("Type") == note_type), "")


def threat(vuln, threat_type):
    """CVRF threats: type 0 = impact, 1 = exploitability, 3 = severity."""
    return next(((t.get("Description") or {}).get("Value", "") for t in vuln.get("Threats", [])
                 if t.get("Type") == threat_type), "")


def load(month):
    req = urllib.request.Request(API.format(month=month), headers={"Accept": "application/json"})
    doc = json.load(urllib.request.urlopen(req, timeout=300))
    rows = []
    for v in doc.get("Vulnerability", []):
        if note(v, 8) not in ("Microsoft", "") or note(v, 7) == "Mariner" or note(v, 6) == "No":
            continue  # other CNAs (Azure Linux, Chromium, ...) and cloud fixes with nothing to do
        flags = dict(re.findall(r"([A-Za-z ]+):([^;]+)", threat(v, 1)))
        scores = v.get("CVSSScoreSets") or [{}]
        best = max(scores, key=lambda s: s.get("BaseScore") or 0)
        rows.append({
            "cve": v["CVE"], "title": (v.get("Title") or {}).get("Value", ""), "tag": note(v, 7),
            "impact": threat(v, 0), "severity": threat(v, 3),
            "cvss": best.get("BaseScore") or 0, "vector": best.get("Vector") or "",
            "exploited": flags.get("Exploited", "").strip() == "Yes",
            "disclosed": flags.get("Publicly Disclosed", "").strip() == "Yes",
            "rating": flags.get("Latest Software Release", "").strip(),
        })
    return rows


def score(r):
    v = r["vector"]
    return (3.0 * (r["rating"] in ("Exploitation More Likely", "Exploitation Detected"))
            + 2.0 * bool(EDGE.search(r["tag"]) and "AV:N" in v)
            + 1.0 * ("AV:N" in v) + 1.0 * ("PR:N" in v) + 0.5 * ("UI:N" in v)
            + IMPACT.get(r["impact"], 0.0))


def headline(r):
    """The bugs that make the news: one packet to a network service, no login, no click, code execution."""
    return (r["impact"] == "Remote Code Execution" and all(p in r["vector"] for p in HEADLINE)
            and bool(EDGE.search(r["tag"])))


def rank(rows, top, cap, watch):
    for r in rows:
        r["score"] = round(score(r), 2)
    rows.sort(key=lambda r: (-r["score"], -r["cvss"], r["cve"]))
    must = [r for r in rows if r["exploited"] or r["disclosed"]]
    lead, per_tag = [], {}
    for r in rows:
        if r not in must and headline(r) and (not cap or per_tag.get(r["tag"], 0) < cap):
            per_tag[r["tag"]] = per_tag.get(r["tag"], 0) + 1
            lead.append(r)
    rest = [r for r in rows if r not in must and r not in lead]
    picked = []
    for r in rest:
        if len(picked) == top:
            break
        if cap and per_tag.get(r["tag"], 0) >= cap:
            continue
        per_tag[r["tag"]] = per_tag.get(r["tag"], 0) + 1
        picked.append(r)
    others = [r for r in rest if r not in picked]
    for r in must:
        r["tier"] = "must"
    for r in lead:
        r["tier"] = "headline"
    for r in picked:
        r["tier"] = "top"
    for i, r in enumerate(others):
        r["tier"] = "watch" if i < watch else "rest"
    return must + lead + picked + others


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("month", help="CVRF id, e.g. 2026-Dec")
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--cap", type=int, default=3)
    ap.add_argument("--watch", type=int, default=50)
    ap.add_argument("--csv", help="write every row to this CSV file")
    a = ap.parse_args()

    ranked = rank(load(a.month), a.top, a.cap, a.watch)
    count = {t: sum(r["tier"] == t for r in ranked) for t in ("must", "headline", "top", "watch", "rest")}
    print(f"{a.month}: {len(ranked)} Microsoft CVEs needing action  {count}")
    for r in ranked:
        if r["tier"] in ("must", "headline", "top"):
            why = "exploited" if r["exploited"] else "disclosed" if r["disclosed"] else f"{r['score']:.1f}"
            print(f"{r['tier']:8} {why:9} {r['cve']:16} {r['cvss']:>4}  {r['tag'][:28]:28}  {r['title'][:60]}")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(ranked[0].keys()))
            w.writeheader()
            w.writerows(ranked)
        print(f"wrote {a.csv}")


if __name__ == "__main__":
    sys.exit(main())
