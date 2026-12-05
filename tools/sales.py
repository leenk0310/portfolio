#!/usr/bin/env python3
"""CPA 판매 성과 계산 → assets/data.js 의 cpa 갱신

원본 자료는 private/ 폴더에 두고 git에는 올리지 않아요(.gitignore).
  private/mrt/          마이리얼트립 '주문일괄다운' 파일(.zip 또는 .xlsx)을 그대로 모아 둬요.
  private/sesigan.tsv   세시간전 '예상 수익 현황'을 옮겨 적은 표 (구분, 판매금액, 수익 / 0이면 취소)
                        "# clicks<TAB>숫자" 줄에 누적 클릭 수를 적어 두면 전환율을 계산해요.

마이리얼트립은 매달 '최근 3개월'만 받아서 private/mrt 에 넣으면 돼요.
파일 이름의 기간(주문일괄다운_시작_끝_받은날)을 읽어서, 기간이 겹치는 날짜는
가장 최근에 받은 파일 기준으로 계산해요. 환불은 원래 예약일 줄에 음수로 들어와요.

쇼핑커넥트·쿠팡 파트너스는 규정상 어떤 숫자도 다루지 않아요.

  python3 tools/sales.py            # 미리보기
  python3 tools/sales.py --apply    # data.js 반영
"""
import collections
import datetime as dt
import glob
import io
import os
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIVATE = os.path.join(ROOT, "private")
MRT_DIR = os.path.join(PRIVATE, "mrt")
SESIGAN = os.path.join(PRIVATE, "sesigan.tsv")
DATA_JS = os.path.join(ROOT, "assets", "data.js")
KST = dt.timezone(dt.timedelta(hours=9))
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PERIOD_RE = re.compile(r"(\d{4}-\d{2}-\d{2})_(\d{4}-\d{2}-\d{2})_(\d{8})")


# ---------- xlsx (추가 설치 없이 읽기) ----------
def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_xlsx(data):
    z = zipfile.ZipFile(io.BytesIO(data))
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
            ss.append("".join(t.text or "" for t in si.iter(NS + "t")))
    rows = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        row = {}
        for c in r.iter(NS + "c"):
            v, t = c.find(NS + "v"), c.get("t")
            if t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(NS + "t"))
            elif v is None:
                continue
            elif t == "s":
                val = ss[int(v.text)]
            else:
                val = v.text
            row[_col(c.get("r"))] = val
        if row:
            rows.append([row.get(i, "") for i in range(max(row) + 1)])
    return rows


def mrt_files():
    """(이름, xlsx 바이트) 목록. zip 안의 xlsx도 풀지 않고 메모리에서 읽어요."""
    out = []
    for p in sorted(glob.glob(os.path.join(MRT_DIR, "*"))):
        name = unicodedata.normalize("NFC", os.path.basename(p))
        if p.endswith(".xlsx"):
            out.append((name, open(p, "rb").read()))
        elif p.endswith(".zip"):
            z = zipfile.ZipFile(p)
            for n in z.namelist():
                if n.endswith(".xlsx"):
                    out.append((name, z.read(n)))
    return out


# ---------- 마이리얼트립 ----------
def mrt_summary():
    files = []
    for name, data in mrt_files():
        m = PERIOD_RE.search(name)
        if not m:
            sys.exit(f"파일 이름에서 기간을 못 읽었어요: {name}\n  (마이리얼트립에서 받은 이름 그대로 두세요)")
        rows = read_xlsx(data)
        head, body = rows[0], rows[1:]
        idx = {h: i for i, h in enumerate(head)}
        for need in ("예약일", "예약 ID", "주문 구분", "상품군", "판매 금액"):
            if need not in idx:
                sys.exit(f"{name}: '{need}' 열이 없어요. 주문일괄다운 파일이 맞는지 확인해 주세요.")
        files.append({"name": name, "start": m[1], "end": m[2], "got": m[3], "idx": idx, "rows": body})
    if not files:
        sys.exit(f"{MRT_DIR} 에 주문일괄다운 파일이 없어요")

    def owner(day):
        # 그 날짜를 포함하는 파일 중 가장 최근에 받은 것 (같으면 나중 파일)
        best = None
        for i, f in enumerate(files):
            if f["start"] <= day <= f["end"] and (best is None or (f["got"], i) >= (files[best]["got"], best)):
                best = i
        return best

    rows = []
    for i, f in enumerate(files):
        ix = f["idx"]
        for r in f["rows"]:
            g = lambda k: r[ix[k]] if ix[k] < len(r) else ""
            day = g("예약일")[:10]
            if owner(day) != i:
                continue  # 더 최근에 받은 파일이 이 날짜를 맡아요
            rows.append({"day": day, "id": g("예약 ID"), "kind": g("주문 구분"),
                         "cat": re.sub(r"^카테고리\((.*)\)$", r"\1", g("상품군")),
                         "sales": float(g("판매 금액") or 0)})

    paid = {r["id"] for r in rows if r["kind"] == "결제완료"}
    refunded = {r["id"] for r in rows if r["kind"] == "환불완료"}
    cats = collections.defaultdict(float)
    for r in rows:
        cats[r["cat"]] += r["sales"]
    days = sorted(r["day"] for r in rows)
    covered = sorted({(f["start"], f["end"]) for f in files})
    return {
        "sales": round(sum(r["sales"] for r in rows)),
        "orders": len(paid - refunded),
        "cats": dict(sorted(cats.items(), key=lambda t: -t[1])),
        "rows": len(rows),
        "first": days[0] if days else "", "last": days[-1] if days else "",
        "got": max(f["got"] for f in files),
        "gaps": _gaps(covered),
    }


def _gaps(periods):
    """받은 파일 기간 사이에 빈 날짜가 있으면 알려 줘요."""
    out, end = [], None
    for s, e in periods:
        if end and dt.date.fromisoformat(s) > dt.date.fromisoformat(end) + dt.timedelta(days=1):
            out.append(f"{end} ~ {s}")
        end = max(end or e, e)
    return out


# ---------- 세시간전 ----------
def sesigan_summary():
    if not os.path.exists(SESIGAN):
        return None
    clicks, rows = None, []
    for line in open(SESIGAN, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("# clicks"):
            clicks = int(line.split("\t")[1].replace(",", ""))
        elif line and not line.startswith("#") and not line.startswith("구분"):
            p, s, e = line.split("\t")[:3]
            rows.append((p, int(s.replace(",", "")), int(e.replace(",", ""))))
    ok = [r for r in rows if r[1] > 0]
    return {"sales": sum(r[1] for r in ok), "orders": len(ok), "all": len(rows), "clicks": clicks,
            "rate": round(len(ok) / clicks * 100, 1) if clicks else None}


# ---------- data.js ----------
def man(n):
    return f"{n / 10000:,.0f}만"


def apply(mrt, ses):
    src = open(DATA_JS, encoding="utf-8").read()
    total = mrt["sales"] + (ses["sales"] if ses else 0)
    orders = mrt["orders"] + (ses["orders"] if ses else 0)
    got = dt.datetime.strptime(mrt["got"], "%Y%m%d")
    asof = got.strftime("%Y. %m. %d.")
    top = [k for k in mrt["cats"]][:2]

    def sub(pattern, repl, s):
        new, n = re.subn(pattern, repl, s, count=1, flags=re.S)
        if n != 1:
            sys.exit(f"data.js에서 고칠 자리를 못 찾았어요: {pattern}")
        return new

    basis = (f"   * {got:%Y.%m.%d} 기준 계산 근거 (tools/sales.py가 자동으로 써요):\n"
             f"   *  - 마이리얼트립: 주문일괄다운 {mrt['first'][:7].replace('-', '.')}~{mrt['last'].replace('-', '.')} ({mrt['rows']}행), "
             f"환불 반영 순판매금액 {mrt['sales']:,}원 · 환불 안 된 예약 {mrt['orders']}건\n")
    if ses:
        basis += (f"   *  - 세시간전: 예상 수익 현황 {ses['all']}건 중 정상 {ses['orders']}건, 판매금액 합 {ses['sales']:,}원"
                  + (f" · 클릭 {ses['clicks']:,} → 전환율 {ses['rate']}%" if ses["rate"] is not None else "") + "\n")
    basis += f"   *  - 합계 {total:,}원 · 주문 {orders}건 · 주문 1건당 평균 약 {man(total / orders)} 원 */"

    src = sub(r"   \* [0-9.]+ 기준 계산 근거.*?\*/", lambda m: basis, src)
    src = sub(r"(cpa: \{.*?totalSales: )\d+", rf"\g<1>{total}", src)
    src = sub(r"(cpa: \{.*?orders: )\d+", rf"\g<1>{orders}", src)
    src = sub(r"(cpa: \{.*?topCategories: )\[[^\]]*\][^\n]*",
              lambda m: m[1] + "[" + ", ".join(f'"{c}"' for c in top) + "],   // 마이리얼트립 판매금액 기준: "
              + " · ".join(f"{k} {man(v)}" for k, v in list(mrt["cats"].items())[:3] if v > 0), src)
    src = sub(r'(cpa: \{.*?asOf: )"[^"]*"', rf'\g<1>"{asof}"', src)
    src = sub(r'(name: "마이리얼트립", sales: )\d+', rf"\g<1>{mrt['sales']}", src)
    if ses:
        src = sub(r'(name: "세시간전", sales: )\d+', rf"\g<1>{ses['sales']}", src)
        if ses["rate"] is not None:
            src = sub(r'(name: "세시간전", sales: \d+, rate: )[0-9.]+', rf"\g<1>{ses['rate']}", src)
        src = sub(r'(name: "세시간전".*?// )[^\n]*',
                  lambda m: m[1] + f"정상 {ses['orders']}건 합계" + (f" · 전환율 {ses['orders']} ÷ 클릭 {ses['clicks']:,}" if ses["clicks"] else ""), src)
    open(DATA_JS, "w", encoding="utf-8").write(src)


def main():
    mrt, ses = mrt_summary(), sesigan_summary()
    total = mrt["sales"] + (ses["sales"] if ses else 0)
    orders = mrt["orders"] + (ses["orders"] if ses else 0)
    print(f"마이리얼트립  {mrt['first']} ~ {mrt['last']} · {mrt['rows']}행 · 순판매 {mrt['sales']:,}원 · 예약 {mrt['orders']}건 (받은 날 {mrt['got']})")
    print("  분야별 " + " · ".join(f"{k} {man(v)}" for k, v in mrt["cats"].items()))
    if mrt["gaps"]:
        print("  ! 받은 파일 사이에 빠진 기간이 있어요: " + ", ".join(mrt["gaps"]))
    if ses:
        print(f"세시간전      정상 {ses['orders']}건 / 전체 {ses['all']}건 · 판매 {ses['sales']:,}원 · 전환율 {ses['rate']}% (클릭 {ses['clicks']})")
    print(f"합계 {total:,}원 · 주문 {orders}건 · 1건당 약 {man(total / orders)} 원")
    if "--apply" in sys.argv:
        apply(mrt, ses)
        print("data.js 갱신 완료")
    else:
        print("(미리보기예요. 반영하려면 --apply)")


if __name__ == "__main__":
    main()
