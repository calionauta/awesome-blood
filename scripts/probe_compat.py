#!/usr/bin/env python3
"""CI verification probe: measured `blood check` verdicts for a prioritised
subset of the index, written to compat.yaml (declared versions stay in
index.yaml; measured verdicts live here and are never inferred).

Selection (cap 250, in priority order):
  Tier A - mandatory: maintainer's five packages, lestercrafton six,
           trash-boy/vein, Zul-Qarnain/blood-instructor.
  Tier B - entries with an explicitly declared Blood version.
  Tier C - verified entries by stars, filtered at selection time via the
           GitHub API to repos that ship a root package.blood and were
           pushed within the last 180 days (skipped without a token).
Official packages sharing anomalyco/blood and watchlist entries are excluded.

Usage:
  probe_compat.py --select [--limit 250]          # print selected repos JSON
  probe_compat.py --shard 0/10 --out shard.yaml   # probe one shard
  probe_compat.py --probe owner/repo [...] --out compat.yaml
  probe_compat.py --merge shard*.yaml --out compat.yaml
Env: BLOOD_BIN (default: blood), BLOOD_VERSION (default 0.0.26),
     GITHUB_TOKEN for Tier C API filtering, RUN_URL for provenance.
"""
import argparse, concurrent.futures, datetime, json, os, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
MANDATORY = [
    "monikalnbo/blood-kit", "monikalnbo/blood-graphics", "monikalnbo/blood-net",
    "monikalnbo/blood-agent", "monikalnbo/blood-pip",
    "lestercrafton/blood-cassette", "lestercrafton/blood-mcp-http",
    "lestercrafton/blood-preflight", "lestercrafton/blood-scrub",
    "lestercrafton/blood-meter", "lestercrafton/blood-route",
    "trash-boy/vein", "Zul-Qarnain/blood-instructor",
]
AKASH_FEED = "https://awesome-blood.pages.dev/data/compat.json"
AKASH_SOURCE = "AkashPriyadarshii/awesome-blood (CC0 feed: awesome-blood.pages.dev/data/compat.json)"
OWN_SOURCE = "monikalnbo/awesome-blood (scripts/probe_compat.py)"
REAL = ("pass", "fail")  # infra-error/skip/error never overwrite a real verdict
GH = re.compile(r"^https://github\.com/([\w.-]+/[\w.-]+?)(?:\.git)?/?$")


def full_name(entry):
    m = GH.match(entry.get("repo", ""))
    return m.group(1) if m else None


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com/{path}",
        headers={"User-Agent": "awesome-blood-probe/1.0",
                 "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


def tier_c_ok(full):
    """package.blood at root + pushed within 180 days (API evidence)."""
    try:
        meta = api(f"repos/{full}")
        pushed = datetime.datetime.fromisoformat(meta["pushed_at"].replace("Z", "+00:00"))
        if (datetime.datetime.now(datetime.timezone.utc) - pushed).days > 180:
            return False
        branch = meta["default_branch"]
        tree = api(f"repos/{full}/git/trees/{branch}?recursive=1")
        return any(x["path"].endswith("package.blood")
                   for x in tree.get("tree", []))
    except Exception as e:
        if not getattr(tier_c_ok, "_warned", False):
            tier_c_ok._warned = True
            print(f"tier_c_ok first failure {full}: {e}", file=sys.stderr)
        return False


def select(index, limit=250):
    pkgs = index.get("packages", [])
    by_full = {}
    for e in pkgs:
        f = full_name(e)
        if f and not e.get("official"):
            by_full.setdefault(f.lower(), (f, e))
    watch = {full_name(e).lower() for e in index.get("watchlist", []) if full_name(e)}
    picked, seen = [], set()

    def take(full, tier):
        key = full.lower()
        if key in seen or key in watch or len(picked) >= limit:
            return
        seen.add(key)
        picked.append({"repo": by_full.get(key, (full, {}))[0], "tier": tier})

    for f in MANDATORY:
        take(f, "A-mandatory")
    for f, e in sorted(by_full.values(), key=lambda x: -(x[1].get("stars") or 0)):
        if (e.get("blood_versions") or ["unknown"]) != ["unknown"]:
            take(f, "B-declared")
    cands = [(f, e) for f, e in by_full.values()
             if e.get("verified") is not False and f.lower() not in seen]
    covered = set()
    cf = ROOT / "compat.yaml"
    if cf.exists():
        doc = yaml.safe_load(cf.read_text(encoding="utf-8")) or {}
        covered = {r["repo"].lower() for r in doc.get("results", [])
                   if r.get("verdict") in REAL}
    # Our probe优先补 Akash 轮换未覆盖的仓库: uncovered first, then stars.
    cands.sort(key=lambda x: (x[0].lower() in covered, -(x[1].get("stars") or 0)))
    use_api = bool(os.environ.get("GITHUB_TOKEN"))
    if use_api:
        pool = cands[:320]  # 2 API calls each; stay under token rate limit
        with concurrent.futures.ThreadPoolExecutor(8) as ex:
            oks = list(ex.map(lambda fe: tier_c_ok(fe[0]), pool))
        filtered = [fe for fe, ok in zip(pool, oks) if ok]
        if filtered:
            cands = filtered
        else:
            # Actions installation tokens get 403 on other repos' API;
            # fall back to verified+uncovered+stars and let the probe
            # itself record package.blood evidence (has_package_blood).
            print("tier C API filter unavailable; falling back to "
                  "verified/uncovered/stars", file=sys.stderr)
            use_api = False
    for f, e in cands:
        if len(picked) >= limit:
            break
        take(f, "C-package-blood-active" if use_api else "C-verified-stars")
    return picked


def probe(full, blood_bin, version):
    rec = {"repo": full, "source": OWN_SOURCE,
           "probe_runner": "monikalnbo/awesome-blood probe.yml",
           "blood_version": version,
           "checked_at": datetime.datetime.now(datetime.timezone.utc)
           .strftime("%Y-%m-%dT%H:%M:%SZ"),
           "run_url": os.environ.get("RUN_URL", "")}
    with tempfile.TemporaryDirectory(prefix="blood-probe-") as td:
        dest = Path(td) / "repo"
        clone = subprocess.run(
            ["git", "clone", "--depth", "1", "--quiet",
             f"https://github.com/{full}.git", str(dest)],
            capture_output=True, text=True, timeout=180)
        if clone.returncode != 0:
            rec.update(verdict="error", head_sha="",
                       detail="clone failed (empty, private or unreachable repo)")
            return rec
        sha = subprocess.run(["git", "-C", str(dest), "rev-parse", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
        rec["head_sha"] = sha
        manifests = sorted(dest.rglob("package.blood"),
                             key=lambda x: len(x.parts))
        rec["has_package_blood"] = bool(manifests)
        # Check at root when possible, else the shallowest package dir
        # (many Blood projects keep package.blood in a subdir).
        check_dir = dest if (dest / "package.blood").exists() else \
            (manifests[0].parent if manifests else dest)
        rec["subdir"] = "" if check_dir == dest else \
            str(check_dir.relative_to(dest))
        if not any(dest.rglob("*.blood")):
            rec.update(verdict="error", detail="no .blood files in tree")
            return rec
        env = dict(os.environ, BLOOD_CACHE_DIR=str(Path(td) / "cache"),
                   BLOOD_TOOLCHAIN="local")  # measure code vs this compiler, not pin policy
        try:
            r = subprocess.run([blood_bin, "check"], cwd=check_dir, env=env,
                               capture_output=True, text=True, timeout=180)
            rec["verdict"] = "pass" if r.returncode == 0 else "fail"
            rec["detail"] = (r.stdout + r.stderr).strip().splitlines()[-1][:200] \
                if (r.stdout + r.stderr).strip() else f"exit {r.returncode}"
        except subprocess.TimeoutExpired:
            rec.update(verdict="error", detail="blood check timed out (180s)")
        except Exception as e:
            rec.update(verdict="error", detail=f"probe error: {e}"[:200])
    return rec


def merge_records(existing, new):
    """Real pass/fail beats infra-error/skip/error regardless of age;
    between two real verdicts the newer checked_at wins."""
    out = {r["repo"].lower(): r for r in existing}
    for r in new:
        k = r["repo"].lower(); old = out.get(k)
        if old is None:
            out[k] = r
        elif r.get("verdict") in REAL and old.get("verdict") not in REAL:
            out[k] = r
        elif r.get("verdict") in REAL and old.get("verdict") in REAL \
                and str(r.get("checked_at", "")) >= str(old.get("checked_at", "")):
            out[k] = r
        # else: infra/skip/error never overwrites a real older verdict
    return list(out.values())


def akash_records(src=AKASH_FEED):
    raw = Path(src).read_text(encoding="utf-8") if Path(src).exists() else \
        urllib.request.urlopen(urllib.request.Request(
            src, headers={"User-Agent": "awesome-blood-probe/1.0"}),
            timeout=60).read().decode("utf-8")
    feed = json.loads(raw)
    if feed.get("schema_version") != 1:
        raise SystemExit(f"Akash feed schema_version {feed.get('schema_version')!r} != 1; ingest deliberately")
    out = []
    for r in (feed.get("results") or {}).values():
        out.append({"repo": r["repo"], "source": AKASH_SOURCE,
                    "probe_runner": "AkashPriyadarshii/awesome-blood compat probe",
                    "blood_version": r.get("blood_version", ""),
                    "checked_at": r.get("checked_at", ""),
                    "run_url": r.get("run_url", ""),
                    "head_sha": r.get("head_sha", ""),
                    "subdir": r.get("subdir", ""),
                    "verdict": r.get("status", "error"),
                    "detail": (r.get("summary") or "")[:200]})
    print(f"akash feed: {len(out)} records, updated {feed.get('updated_at')}")
    return out


def dump(records, out, version):
    for r in records:
        r.setdefault("source", OWN_SOURCE)
        r.setdefault("probe_runner", "monikalnbo/awesome-blood probe.yml")
    records = sorted(records, key=lambda r: r["repo"].lower())
    doc = {"blood_version": version, "probe": "blood check (exit 0 = pass)",
           "sources": [OWN_SOURCE, AKASH_SOURCE],
           "selection_cap": 250, "total_probed": len(records),
           "results": records}
    Path(out).write_text(
        "# Measured CI verdicts only. Declared versions live in index.yaml;\n"
        "# a repo absent here is unmeasured, never inferred.\n" +
        yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8")
    counts = {}
    for r in records:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(f"wrote {out}: {len(records)} probed, verdicts {counts}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--select", action="store_true")
    ap.add_argument("--shard", help="i/n")
    ap.add_argument("--selection", help="selection JSON from --select (avoids re-selecting per shard)")
    ap.add_argument("--probe", nargs="+", metavar="OWNER/REPO")
    ap.add_argument("--merge", nargs="+", metavar="SHARD.yaml")
    ap.add_argument("--ingest-akash", nargs="?", const=AKASH_FEED, metavar="URL_OR_PATH")
    ap.add_argument("--limit", type=int, default=250)
    ap.add_argument("--out", default="compat.yaml")
    a = ap.parse_args()
    version = os.environ.get("BLOOD_VERSION", "0.0.26")
    blood_bin = os.environ.get("BLOOD_BIN", "blood")
    index = yaml.safe_load((ROOT / "index.yaml").read_text(encoding="utf-8"))
    if a.merge or a.ingest_akash:
        records = []
        existing = ROOT / "compat.yaml"
        if existing.exists() and Path(a.out).resolve() == existing.resolve():
            records = (yaml.safe_load(existing.read_text(encoding="utf-8")) or {}).get("results", [])
        for f in a.merge or []:
            doc = yaml.safe_load(Path(f).read_text(encoding="utf-8")) or {}
            records = merge_records(records, doc.get("results", []))
        if a.ingest_akash:
            records = merge_records(records, akash_records(a.ingest_akash))
        dump(records, a.out, version)
        return 0
    if a.probe:
        dump([probe(f, blood_bin, version) for f in a.probe], a.out, version)
        return 0
    if a.selection:
        picked = json.loads(Path(a.selection).read_text(encoding="utf-8"))
    else:
        picked = select(index, a.limit)
    if a.select:
        if a.out != "compat.yaml":
            Path(a.out).write_text(json.dumps(picked), encoding="utf-8")
        print(json.dumps(picked, indent=1))
        print(f"# selected {len(picked)}", file=sys.stderr)
        return 0
    if a.shard:
        i, n = (int(x) for x in a.shard.split("/"))
        mine = [p for k, p in enumerate(picked) if k % n == i]
        print(f"shard {i}/{n}: {len(mine)} repos")
        records = []
        for p in mine:
            r = probe(p["repo"], blood_bin, version)
            r["tier"] = p["tier"]
            records.append(r)
            print(f"  {r['verdict']:5} {p['repo']}")
        dump(records, a.out, version)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
