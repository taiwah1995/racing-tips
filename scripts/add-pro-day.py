#!/usr/bin/env python3
"""加一個賽馬日嘅「完整分析」。用法：python3 scripts/add-pro-day.py <檔案.json>
檢查格式 → 放入 data/pro/ → 更新 index.json 同 silks.json。有錯就停，唔會改任何檔案。"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRO = ROOT / "data" / "pro"


def check(d, lib, meeting):
    err, warn = [], []
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(d.get("date"))):
        err.append("date 格式要係 YYYY-MM-DD")
    if d.get("venue") not in ("沙田", "快活谷"):
        err.append("venue 只可以係 沙田 或 快活谷")
    if not d.get("races"):
        err.append("冇 races")
    for k in ("brand", "weekday", "updated", "odds", "bankers", "jockeys"):
        if k not in d:
            err.append(f"欠 {k}")
    seen = set()
    for r in d.get("races", []):
        n, hs = r.get("no"), r.get("runners", [])
        for k in ("name", "cls", "dist", "time", "shape", "bets"):
            if not r.get(k):
                err.append(f"第{n}場欠 {k}")
        nos = [h.get("no") for h in hs]
        if len(nos) != len(set(nos)):
            err.append(f"第{n}場馬號重複")
        if sorted(h["pick"] for h in hs if h.get("pick")) != [1, 2, 3, 4]:
            err.append(f"第{n}場四甲唔齊或者重複")
        for key, label in (("draw", "檔位"), ("ab", "A1 A2 A3 位置")):
            v = [h[key] for h in hs if h.get(key)]
            if len(v) != len(set(v)):
                err.append(f"第{n}場{label}重複")
            if len(v) < len(hs):
                warn.append(f"第{n}場有 {len(hs) - len(v)} 匹冇{label}")
        for h in hs:
            tag = f"第{n}場 {h.get('no')} {h.get('name')}"
            for k in ("no", "name", "jockey", "score", "line"):
                if h.get(k) in (None, ""):
                    err.append(f"{tag} 欠 {k}")
            if h.get("pick") and h.get("style") not in ("放", "前", "中", "後"):
                err.append(f"{tag} 跑法唔啱")
            if h.get("ab") and not re.fullmatch(r"A\d\.\d+", h["ab"]):
                err.append(f"{tag} 位置格式要似 A2.1")
            if not h.get("win"):
                warn.append(f"{tag} 冇獨贏賠率，成場機會率會計唔到")
            if h.get("code") not in lib:
                warn.append(f"{tag} 冇綵衣")
            seen.add((n, h.get("no")))
    for b in d.get("bankers", []):
        if (b.get("race"), b.get("no")) not in seen:
            err.append(f"馬膽第{b.get('race')}場 {b.get('no')} 號搵唔到")
    if meeting:
        cols = ("first", "second", "third", "dark")
        races = {r["no"]: r for r in d.get("races", [])}
        for t in meeting.get("tipsTable", []):
            for i, c in enumerate(cols, 1):
                want = (t.get(c) or {}).get("no")
                got = next((h["no"] for h in races.get(t["race"], {}).get("runners", []) if h.get("pick") == i), None)
                if want != got:
                    warn.append(f"第{t['race']}場第{i}選同主網站大表唔夾：{got} / {want}")
    else:
        warn.append("主網站未有呢日嘅大表，要加咗先會出按鈕")
    return err, warn


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    day = f"{d.get('date')}-{'st' if d.get('venue') == '沙田' else 'hv'}"
    silks = json.loads((PRO / "silks.json").read_text(encoding="utf-8"))
    lib = {**silks, **d.get("silks", {})}
    mf = ROOT / "data" / "meetings" / f"{day}.json"
    err, warn = check(d, lib, json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else None)
    for w in warn:
        print("留意：" + w)
    if err:
        sys.exit("\n".join("錯誤：" + e for e in err) + "\n未有改任何檔案。")
    idx = json.loads((PRO / "index.json").read_text(encoding="utf-8"))
    days = sorted({day, *idx["days"]}, reverse=True)
    (PRO / f"{day}.json").write_text(Path(sys.argv[1]).read_text(encoding="utf-8"), encoding="utf-8")
    (PRO / "index.json").write_text(json.dumps({"days": days}, indent=1) + "\n", encoding="utf-8")
    if lib != silks:
        (PRO / "silks.json").write_text(json.dumps(lib, indent=0, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"完成：{day}，{len(d['races'])} 場，新綵衣 {len(lib) - len(silks)} 件")


if __name__ == "__main__":
    main()
