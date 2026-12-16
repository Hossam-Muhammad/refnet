import asyncio, sys

import db, providers, worker
from config import WORKERS, GAP, COUNTRY_PREF


def harvest():
    total = 0
    for p in providers.all_providers():
        try:
            nums = p.numbers(COUNTRY_PREF)
        except Exception:
            nums = []
        n = db.add_numbers(p.name, nums)
        print(f"{p.name}: +{n}")
        total += n
    print(f"new numbers: {total}")


async def run(limit):
    rows = db.queue(limit)
    if not rows:
        print("queue empty — شغّل harvest")
        return
    sem = asyncio.Semaphore(WORKERS)
    provs = {p.name: p for p in providers.all_providers()}
    done = 0

    async def one(r):
        nonlocal done
        p = provs.get(r["provider"])
        if not p:
            return
        st = await worker.process(r["phone"], p, sem)
        done += 1
        print(f"[{done}/{len(rows)}] +{r['phone']} -> {st}", flush=True)
        await asyncio.sleep(GAP[0] / WORKERS if st == "credited" else 12)

    await asyncio.gather(*(one(r) for r in rows))


def status():
    s = db.stats()
    print(f"new={s['new']} taken={s['taken']} credited={s['done']} pending={s['pending']} failed={s['failed']}")
    print(f"earned ≈ ${s['done'] * 0.20:.2f} / $5.00")


def main():
    db.init()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "harvest":
        harvest()
    elif cmd == "run":
        asyncio.run(run(int(sys.argv[2]) if len(sys.argv) > 2 else 25))
    elif cmd == "status":
        status()
    else:
        print("harvest | run <n> | status")


if __name__ == "__main__":
    main()