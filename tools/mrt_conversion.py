#!/usr/bin/env python3
"""마이리얼트립 전환율 대조: 마이링크 화면의 링크별 값이 주문 엑셀과 맞는지 확인해요.

  python3 tools/mrt_conversion.py 경로/mrt_links.json

미리보기만 해요. 사이트 데이터는 바꾸지 않아요. 링크 ID는 화면에 찍지 않아요.
- 전환율 = 화면의 예약(취소 포함) ÷ 클릭
- 화면과 엑셀을 같은 날 받아야 비교할 수 있어요
"""
import collections
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sales as S  # noqa: E402
import sitedata as SD  # noqa: E402

KEYS = {"linkId", "createdAt", "clicks", "bookings", "grossSales"}


def load_links(path):
    d = json.load(open(path, encoding="utf-8"))
    bad, links = [], {}
    if d.get("type") != "mrt-links" or not SD.DATE_RE.match(str(d.get("asOf", ""))):
        sys.exit('type은 "mrt-links", asOf는 YYYY-MM-DD여야 해요')
    for i, x in enumerate(d.get("links") or [], 1):
        num = all(isinstance(x.get(k), int) and not isinstance(x.get(k), bool) and x[k] >= 0 for k in ("clicks", "bookings", "grossSales"))
        lid = str(x.get("linkId") or "")
        if set(x) != KEYS or not num or not re.fullmatch(r"\d+", lid) or not SD.DATE_RE.match(str(x.get("createdAt", ""))):
            bad.append(f"{i}번째 줄: 칸 이름·숫자·날짜·ID(숫자만)를 확인해 주세요")
        elif lid in links:
            bad.append(f"{i}번째 줄: 같은 링크 ID가 또 있어요")
        else:
            links[lid] = x
    if bad or not links:
        sys.exit("파일을 읽지 못했어요:\n - " + "\n - ".join(bad[:10] or ["링크가 없어요"]))
    if d.get("linkCount") != len(links):
        sys.exit(f"linkCount({d.get('linkCount')})와 실제 링크 수({len(links)})가 달라요. 빠진 링크가 있는지 확인해 주세요")
    return d["asOf"], links


def summarize(as_of, links, rows, got):
    paid, refunded, gross = (collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(float))
    for r in rows:
        if r["kind"] == "결제완료":
            paid[r["link"]].add(r["id"])
            gross[r["link"]] += r["sales"]
        elif r["kind"] == "환불완료":
            refunded[r["link"]].add(r["id"])
    known = {k: v for k, v in paid.items() if k}
    clicks = sum(x["clicks"] for x in links.values())
    return {
        "clicks": clicks, "bookings": sum(x["bookings"] for x in links.values()),
        "paidAll": sum(map(len, paid.values())), "paidKnown": sum(map(len, known.values())),
        "netAll": sum(len(v - refunded[k]) for k, v in paid.items()),
        "missing": len([k for k in known if k not in links]),
        "amountOk": sum(abs(x["grossSales"] - gross.get(k, 0)) < 1 for k, x in links.items()),
        "sameDay": got == as_of,
    }


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    as_of, links = load_links(sys.argv[1])
    mrt = S.mrt_summary()
    got = dt.datetime.strptime(mrt["got"], "%Y%m%d").strftime("%Y-%m-%d")
    r = summarize(as_of, links, mrt["detail"], got)
    pct = lambda n: f"{n / r['clicks'] * 100:.2f}%" if r["clicks"] else "계산 불가"
    print(f"전환율 {pct(r['bookings'])} = 화면 예약 {r['bookings']:,}건(취소 포함) ÷ 클릭 {r['clicks']:,}회 · 링크 {len(links)}개")
    print(f"  엑셀 대조: 취소 포함 {r['paidAll']:,}건 · 취소 제외 {r['netAll']:,}건 · 거래액이 맞는 링크 {r['amountOk']}/{len(links)}개 · 화면에 없는 링크 {r['missing']}개")
    print(f"  낮게 잡으면 {pct(r['paidKnown'])} (엑셀에서 링크 ID가 확인된 예약 {r['paidKnown']:,}건만)")
    if not r["sameDay"]:
        print(f"! 기준일이 달라요 (클릭 {as_of}, 엑셀 {got}). 같은 날 자료로 다시 받아야 공개할 수 있어요")
    if mrt["gaps"]:
        print("! 엑셀에 빠진 기간이 있어요: " + ", ".join(mrt["gaps"]))


if __name__ == "__main__":
    main()
