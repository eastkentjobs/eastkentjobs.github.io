"""
Overnight store of company-site jobs (night/pool.json, kept between runs in GitHub's cache, not in git).

From 5pm to the next morning, reading rounds run every hour: 3 machines each read a share of the company
sites (the ones read longest ago first). After each round this script adds what they read:

  * a site read completely  -> its jobs are replaced by this read (an advert taken down overnight disappears)
  * a site cut short by time -> the new jobs are added to the ones already stored (no duplicates)
  * a site that failed       -> what was stored earlier tonight is kept

Every job is stored once, under its own id. The 7am build makes the board from each site's latest read.

    python scripts/night_pool.py merge shard-out night/pool.json
"""
import datetime as dt
import json
import os
import sys


def night_of(now):
    """Reading from 5pm to the next morning counts as one night, named after the evening it started."""
    return str((now - dt.timedelta(hours=12)).date())


def merge(shard_dir, pool_path):
    now = dt.datetime.now(dt.timezone.utc)
    try:
        pool = json.load(open(pool_path, encoding="utf-8"))
    except (OSError, ValueError):
        pool = {}
    if pool.get("night") != night_of(now):           # a new night: start a fresh list (keep the site memory)
        pool = {"night": night_of(now), "sites": {}, "emp_cache": pool.get("emp_cache", {}), "rounds": 0}
    sites, cache = pool["sites"], pool["emp_cache"]
    finished = cache.setdefault("_finished", {})
    got = 0
    for fn in sorted(os.listdir(shard_dir)) if os.path.isdir(shard_dir) else []:
        if not fn.endswith(".json"):
            continue
        try:
            r = json.load(open(os.path.join(shard_dir, fn), encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"!! could not read {fn}: {e}")
            continue
        got += 1
        failed, short = set(r["failed"]), set(r["short"])
        for name in r["names"]:
            jobs = [j for j in r["jobs"] if j.get("source") == name]
            prev = sites.get(name)
            reads = (prev or {}).get("reads", 0)
            if name in failed:
                continue                                  # keep what was read earlier tonight
            if name in short:
                if not jobs:
                    continue                              # never got to it this round
                merged = {j["id"]: j for j in (prev or {}).get("jobs", [])}
                merged.update({j["id"]: j for j in jobs})
                sites[name] = {"read_at": (prev or {}).get("read_at") or now.isoformat(timespec="seconds"),
                               "jobs": list(merged.values()), "secs": r["secs_by"].get(name), "found": len(merged),
                               "reads": reads, "partial": not prev or prev.get("partial", True)}
            else:
                sites[name] = {"read_at": now.isoformat(timespec="seconds"), "jobs": jobs, "secs": r["secs_by"].get(name),
                               "found": r["found_by"].get(name, len(jobs)), "reads": reads + 1}
        for name, c in r["cache"].items():
            cache[name] = c
        finished.update(r["done"])
        print(f"Reader {r['shard'] + 1}: {len(r['names'])} sites, {len(r['jobs'])} jobs, "
              f"{len(failed)} failed, {len(short)} out of time")
    pool["rounds"] = pool.get("rounds", 0) + (1 if got else 0)
    os.makedirs(os.path.dirname(pool_path) or ".", exist_ok=True)
    with open(pool_path, "w", encoding="utf-8") as fh:
        json.dump(pool, fh, ensure_ascii=False)
    total = sum(len(x["jobs"]) for x in sites.values())
    print(f"Overnight store ({pool['night']}, round {pool['rounds']}): {len(sites)} sites read so far tonight, "
          f"{total} jobs, {sum(x.get('reads', 0) for x in sites.values())} complete reads")


def combine(pool_path, extra_path):
    """Morning: copy the separate Workday search's results (and its site memory) into the main overnight store."""
    try:
        extra = json.load(open(extra_path, encoding="utf-8"))
    except (OSError, ValueError):
        print("No Workday store tonight")
        return
    pool = json.load(open(pool_path, encoding="utf-8")) if os.path.exists(pool_path) else {"night": extra.get("night"), "sites": {}, "emp_cache": {}}
    if extra.get("night") != pool.get("night"):
        print(f"Workday store is from another night ({extra.get('night')}) - not used")
        return
    for name, x in extra.get("sites", {}).items():
        if x.get("read_at", "") >= pool["sites"].get(name, {}).get("read_at", ""):
            pool["sites"][name] = x
            if name in extra.get("emp_cache", {}):
                pool["emp_cache"][name] = extra["emp_cache"][name]
            fin = extra.get("emp_cache", {}).get("_finished", {})
            if name in fin:
                pool["emp_cache"].setdefault("_finished", {})[name] = fin[name]
    with open(pool_path, "w", encoding="utf-8") as fh:
        json.dump(pool, fh, ensure_ascii=False)
    ws = extra.get("sites", {})
    print(f"Workday search tonight: {len(ws)} companies read, {sum(len(x['jobs']) for x in ws.values())} local jobs")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "merge":
        merge(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "combine":
        combine(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
