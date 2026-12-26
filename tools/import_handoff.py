#!/usr/bin/env python3
"""핸드오프 폴더(구글 드라이브 공유 폴더) → 사이트 데이터(data/site.json) 반영

구름이(수집 에이전트)가 inbox/ 에 넣은 수치(metrics.json)와 상위노출 캡처 파일을 읽어서
형식을 검사하고, 사이트 데이터에 합친 뒤, 결과 보고서를 outbox/ 에 남겨요.
형식은 docs/data-spec.md 에 있어요.

  python3 tools/import_handoff.py                 # 미리보기 (아무것도 바꾸지 않음)
  python3 tools/import_handoff.py --apply         # 반영 + 보고서 + inbox 파일을 archive/로 옮김
  python3 tools/import_handoff.py --handoff 경로   # 핸드오프 폴더 직접 지정

핸드오프 폴더 위치: --handoff > 환경변수 PORTFOLIO_HANDOFF > private/handoff_path.txt
                   > ~/Documents/portfolio-handoff

안전장치
- 공개 불가 플랫폼(네이버 쇼핑커넥트·쿠팡 파트너스)의 숫자는 받아도 사이트에 절대 넣지 않아요.
- 누적 숫자가 이전보다 10% 넘게 줄면 보류하고 보고서에 적어요 (--force 로 반영).
- 집계 기준(basis)이 바뀐 값은 조금만 달라도 '기준 변경'으로 따로 적고 멈춰요
  (사용자 확인 후 --accept-basis blogs 또는 blogs.leenk0310.posts 처럼 자리를 지정해 반영).
- 마이링크 거래액처럼 기준이 다른 참고값은 private/metrics_ledger.json 에만 남아요.
- 이미지 캡처는 inbox/rank_checks/ 에 '노출됨' 기록이 있어야 받아요 (노출 안 된 화면이 올라가는 것 방지).
- 형식이 틀린 값은 건너뛰고, 나머지는 반영해요. site.json 은 검사를 통과해야만 저장돼요.
"""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sitedata as SD  # noqa: E402
import sync_captures as SC  # noqa: E402

DROP_LIMIT = 0.10  # 누적 숫자가 이만큼 넘게 줄면 보류
RISE_LIMIT = 0.30  # 순판매가 이만큼 넘게 뛰면 보류 (거래액 같은 다른 기준이 섞이는 것 방지)
LEDGER = os.path.join(SD.ROOT, "private", "metrics_ledger.json")  # 참고값 보관 (공개 안 함)
CAPTURE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})(?:-(?P<hm>\d{4}))?_(?P<blog>[A-Za-z0-9_-]+?)_(?P<kw>[^_]+?)"
    r"(?:_(?P<dev>pc|mobile))?\.(?P<ext>png|jpe?g|webp|pdf)$", re.I)


def handoff_dir(argv):
    if "--handoff" in argv:
        return os.path.expanduser(argv[argv.index("--handoff") + 1])
    if os.environ.get("PORTFOLIO_HANDOFF"):
        return os.path.expanduser(os.environ["PORTFOLIO_HANDOFF"])
    cfg = os.path.join(SD.ROOT, "private", "handoff_path.txt")
    if os.path.exists(cfg):
        return os.path.expanduser(open(cfg, encoding="utf-8").read().strip())
    return os.path.expanduser("~/Documents/portfolio-handoff")


class Report:
    def __init__(self):
        self.applied, self.held, self.skipped, self.private = [], [], [], []
        self.rebased, self.reference = [], []

    def md(self, when, applied):
        out = [f"# 반영 보고서 · {when}", "",
               "반영 완료" if applied else "미리보기 (아직 반영 안 함)", ""]
        for title, rows in (("반영한 것", self.applied), ("기준이 바뀐 것 (확인 필요)", self.rebased),
                            ("보류한 것 (확인 필요)", self.held), ("참고값 (공개 안 함)", self.reference),
                            ("건너뛴 것 (형식 문제)", self.skipped), ("비공개 처리", self.private)):
            out.append(f"## {title}")
            out += [f"- {r}" for r in rows] or ["- 없음"]
            out.append("")
        return "\n".join(out)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0


# ---------- 수치 ----------
# 판매 수치는 '한 화면에서 같은 날 본 값' 묶음(block)으로 받아요.
#   net      = 사이트 합계에 쓰는 순판매 (분기 1회, 엑셀 등 원본으로 계산한 값만)
#   activity = 성과 화면에서 자동으로 모으는 값 (전환율 = bookings(취소 포함) ÷ clicks 만 사이트에 나가요)
FIELDS = {
    ("myrealtrip", "net"): ("netSales", "netOrders"),
    ("sesigan", "net"): ("netSales", "netOrders"),
    ("myrealtrip", "activity"): ("grossSales", "bookings", "clicks", "linkCount"),
    ("sesigan", "activity"): ("bookings", "validOrders", "clicks", "eligibleAmount"),
}
ACTIVITY_BASIS = {"myrealtrip": "mrt-mylinks-cumulative", "sesigan": "sesigan-dashboard"}
CATEGORIES = ("숙소", "투어", "티켓", "액티비티", "스냅촬영", "여행편의", "마이심", "교통", "렌터카", "미분류")
CAT_FIELDS = ("linkCount", "clicks", "bookings", "grossSales")
TOP_FIELDS = {"productName", "category", "clicks", "bookings", "grossSales", "lastClickedMonth"}


def int_ok(v):
    return is_num(v) and int(v) == v


def jump(old, new):
    return f"{(new - old) / old * 100:+.1f}%" if old else "새 값"


def check_head(rep, path, b, old_as_of):
    """묶음 공통 검사: asOf·sourceUrl. 문제가 있으면 건너뛰고 False."""
    as_of = str(b.get("asOf", ""))
    if not SD.DATE_RE.match(as_of):
        rep.skipped.append(f"{path}: asOf(기준일)가 없거나 YYYY-MM-DD 형식이 아니에요")
    elif as_of > SD.today():
        rep.skipped.append(f"{path}: 기준일이 미래예요 ({as_of})")
    elif old_as_of and as_of < old_as_of:
        rep.skipped.append(f"{path}: 이미 더 최신 값이 있어요 ({old_as_of} > {as_of})")
    elif not SD.url_ok(b.get("sourceUrl")):
        rep.skipped.append(f"{path}: sourceUrl은 물음표·# 뒤를 뺀 https 주소여야 해요")
    else:
        return True
    return False


def basis_change(rep, opt, path, old_basis, new_basis, pairs):
    """기준이 바뀌었으면 줄었든 늘었든 확인받아요. (바뀜, 진행해도 됨)을 돌려줘요."""
    if not old_basis or old_basis == new_basis:
        return False, True
    ok = any(path == a or path.startswith(a + ".") for a in opt["accept"])
    diff = " · ".join(f"{k} {o:,} → {n:,} ({jump(o, n)})" for k, o, n in pairs if o is not None)
    text = f"{path}: {SD.BASES.get(old_basis, old_basis)} → {SD.BASES.get(new_basis, new_basis)} / {diff or '비교할 이전 값 없음'}"
    if ok:
        rep.applied.append(f"[기준 변경 승인] {text}")
    else:
        rep.rebased.append(f"{text} — 맞으면 --accept-basis {path}")
    return True, ok


def guard(rep, opt, path, pairs, rise=False):
    """같은 기준에서 크게 줄거나(누적값), 순판매가 갑자기 뛰면 묶음 전체를 보류해요."""
    ok = True
    for k, old, new in pairs:
        if not old or opt["force"]:
            continue
        if new < old * (1 - DROP_LIMIT):
            rep.held.append(f"{path}.{k}: {old:,} → {new:,} ({jump(old, new)}, 10% 넘게 줄어서 보류. 맞으면 --force)")
            ok = False
        elif rise and new > old * (1 + RISE_LIMIT):
            rep.held.append(f"{path}.{k}: {old:,} → {new:,} ({jump(old, new)}, 갑자기 늘어서 보류. 거래액처럼 다른 기준의 값이 섞였는지 확인. 맞으면 --force)")
            ok = False
    return ok


def log_change(rep, label, old, new, as_of):
    was = f"{old:,}" if old is not None else "없음"
    rep.applied.append(f"{label}: {was} → {new:,} ({as_of} 기준)" if old != new else f"{label}: {new:,} 그대로 ({as_of} 기준으로 확인)")


def read_block(rep, path, b, plat, kind):
    """묶음의 필드 이름·숫자 검사. 쓸 수 있는 값만 돌려주고, 문제가 있으면 None."""
    fields = FIELDS[(plat, kind)]
    extra = {"basis", "sourceUrl", "asOf", "definitions"} | ({"categories", "topLinks"} if (plat, kind) == ("myrealtrip", "activity") else set())
    unknown = [k for k in b if k not in fields and k not in extra]
    if unknown:
        rep.skipped.append(f"{path}: 모르는 이름이 있어요 ({', '.join(unknown)}). 쓸 수 있는 값: {', '.join(fields)}")
        return None
    vals = {k: b[k] for k in fields if b.get(k) is not None}
    bad = [k for k, v in vals.items() if not int_ok(v)]
    if bad:
        rep.skipped.append(f"{path}: {', '.join(bad)}는 0 이상의 정수여야 해요")
        return None
    return {k: int(v) for k, v in vals.items()}


def merge_net(site_plat, name, path, b, plat, rep, opt):
    vals = read_block(rep, path, b, plat, "net")
    if vals is None:
        return False
    if len(vals) != 2:
        rep.skipped.append(f"{path}: netSales와 netOrders는 같은 원본에서 함께 넣어야 해요")
        return False
    if b.get("basis") != SD.NET_BASIS[plat]:
        old = f"지금 {site_plat['sales']:,}원 · 받은 값 {vals['netSales']:,}원 ({jump(site_plat['sales'], vals['netSales'])})" if site_plat.get("sales") else f"받은 값 {vals['netSales']:,}원"
        rep.rebased.append(f"{path}: 기준이 {b.get('basis')}라서 순판매 합계에 쓸 수 없어요 (필요한 기준: {SD.NET_BASIS[plat]}) / {old}")
        return False
    if not check_head(rep, path, b, site_plat.get("asOf") if site_plat.get("sales") is not None else None):
        return False
    pairs = [("netSales", site_plat.get("sales"), vals["netSales"]), ("netOrders", site_plat.get("orders"), vals["netOrders"])]
    changed, ok = basis_change(rep, opt, path, site_plat.get("basis"), b["basis"], pairs)
    if not ok or (not changed and not guard(rep, opt, path, pairs, rise=True)):
        return False
    log_change(rep, f"{name} 순판매금액", site_plat.get("sales"), vals["netSales"], b["asOf"])
    log_change(rep, f"{name} 주문(취소·환불 제외)", site_plat.get("orders"), vals["netOrders"], b["asOf"])
    site_plat.update({"sales": vals["netSales"], "orders": vals["netOrders"], "basis": b["basis"],
                      "asOf": b["asOf"], "sourceUrl": b.get("sourceUrl") or site_plat.get("sourceUrl")})
    return True


def check_breakdown(rep, path, b, vals):
    """카테고리 합계가 전체와 맞는지, 상품 목록에 링크 주소가 섞이지 않았는지 확인해요."""
    out = {}
    cats = b.get("categories")
    if cats is not None:
        good = isinstance(cats, list) and cats and all(
            isinstance(c, dict) and set(c) == {"category", *CAT_FIELDS} and c["category"] in CATEGORIES
            and all(int_ok(c[k]) for k in CAT_FIELDS) for c in cats)
        if not good:
            rep.skipped.append(f"{path}.categories: 칸 이름이나 분야 이름이 달라요 (분야: {', '.join(CATEGORIES)})")
        elif len({c["category"] for c in cats}) != len(cats):
            rep.skipped.append(f"{path}.categories: 같은 분야가 두 번 들어 있어요")
        else:
            off = [f"{k} 합 {sum(c[k] for c in cats):,} ≠ 전체 {vals.get(k, 0):,}" for k in CAT_FIELDS if sum(c[k] for c in cats) != vals.get(k)]
            if off:
                rep.skipped.append(f"{path}.categories: 합계가 전체와 달라요 ({' · '.join(off)})")
            else:
                out["categories"] = cats
    top = b.get("topLinks")
    if top is not None:
        good = isinstance(top, list) and len(top) <= 10 and all(
            isinstance(t, dict) and set(t) <= TOP_FIELDS and t.get("productName") and t.get("category") in CATEGORIES
            and all(int_ok(t[k]) for k in ("clicks", "bookings", "grossSales") if t.get(k) is not None) for t in top)
        if not good or re.search(r"https?:|www\.|myrealtrip\.com", json.dumps(top, ensure_ascii=False)):
            rep.skipped.append(f"{path}.topLinks: 10개까지, 정해진 칸만 넣고 링크 주소는 빼 주세요")
        else:
            out["topLinks"] = top
    return out


def merge_activity(site_plat, ledger, name, path, b, plat, rep, opt):
    vals = read_block(rep, path, b, plat, "activity")
    if not vals:
        if vals is not None:
            rep.skipped.append(f"{path}: 들어 있는 숫자가 없어요")
        return
    if b.get("basis") != ACTIVITY_BASIS[plat]:
        rep.rebased.append(f"{path}: 기준이 {b.get('basis')}로 들어왔어요 (정해진 기준: {ACTIVITY_BASIS[plat]}). 새 기준이면 명세에 먼저 추가해야 해요")
        return
    old = ledger.get(path) or {}
    if not check_head(rep, path, b, old.get("asOf")):
        return
    pairs = [(k, (old.get("values") or {}).get(k), v) for k, v in vals.items()]
    # 화면 설명(정의)이 달라진 것도 기준 변경으로 봐요
    defs = b.get("definitions") if isinstance(b.get("definitions"), dict) else {}
    old_defs = old.get("definitions") or {}
    moved = [f"{k}: {old_defs[k]} → {defs[k]}" for k in defs if k in old_defs and old_defs[k] != defs[k]]
    if moved and not any(path == a or path.startswith(a + ".") for a in opt["accept"]):
        rep.rebased.append(f"{path}: 화면의 집계 설명이 바뀌었어요 ({' · '.join(moved)}) — 맞으면 --accept-basis {path}")
        return
    if not moved and not guard(rep, opt, path, pairs):
        return
    extra = check_breakdown(rep, path, b, vals) if plat == "myrealtrip" else {}
    ledger[path] = {"values": {**(old.get("values") or {}), **vals}, "basis": b["basis"], "definitions": {**old_defs, **defs},
                    "asOf": b["asOf"], "sourceUrl": b.get("sourceUrl"), **extra}
    rep.reference.append(f"{name} ({b['asOf']} 기준, 사이트 합계에는 안 씀): " + " · ".join(f"{k} {v:,}" for k, v in vals.items()))
    if plat in SD.CONVERSION_BASIS and vals.get("clicks") and vals.get("bookings") is not None:
        if vals["bookings"] > vals["clicks"]:
            rep.skipped.append(f"{path}: 예약이 클릭보다 많아서 전환율은 계산하지 않았어요")
            return
        site_plat["conversion"] = {"bookings": vals["bookings"], "clicks": vals["clicks"], "basis": b["basis"],
                                   "asOf": b["asOf"], "sourceUrl": b.get("sourceUrl")}
        rep.applied.append(f"{name} 전환율: {vals['bookings'] / vals['clicks'] * 100:.1f}% (예약 {vals['bookings']:,}건(취소 포함) ÷ 클릭 {vals['clicks']:,}회, {b['asOf']} 기준)")


def merge_sales(site, m, rep, opt, ledger):
    if not isinstance(m, dict):
        if m is not None:
            rep.skipped.append("sales: 객체가 아니에요")
        return
    sales = site.setdefault("sales", {})
    plats = {p.get("key"): p for p in sales.setdefault("platforms", [])}
    net_applied = False
    for key, blocks in m.items():
        if key == "topCategories":
            continue
        if key not in SD.PLATFORMS:
            rep.skipped.append(f"sales.{key}: 모르는 이름이에요 (플랫폼: {', '.join(SD.PLATFORMS)})")
            continue
        name, public = SD.PLATFORMS[key]
        if key not in plats:
            plats[key] = {"key": key, "name": name}
            sales["platforms"].append(plats[key])
        p = plats[key]
        if not public:
            # 숫자는 사이트로 가져오지 않아요 — 이름과 안내 문구만
            for k in [k for k in p if k not in ("key", "name")]:
                p.pop(k)
            p["note"] = SD.PRIVATE_NOTE
            rep.private.append(f"{name}: 받은 숫자는 사이트에 넣지 않았어요 (운영정책상 외부 공개 금지)")
            continue
        if not isinstance(blocks, dict):
            rep.skipped.append(f"sales.{key}: 객체가 아니에요")
            continue
        for kind, b in blocks.items():
            path = f"sales.{key}.{kind}"
            if kind not in ("net", "activity") or not isinstance(b, dict):
                rep.skipped.append(f"{path}: net 또는 activity 묶음 안에 넣어 주세요 (v1의 sales·orders·clicks는 더 이상 받지 않아요)")
            elif kind == "net":
                net_applied |= merge_net(p, name, path, b, key, rep, opt)
            else:
                merge_activity(p, ledger, name, path, b, key, rep, opt)
        if p.get("sales") is not None:
            p.pop("note", None)
    SD.sync_sales_asof(sales)
    tc = m.get("topCategories")
    if tc is not None:
        if net_applied and isinstance(tc, list) and all(isinstance(t, str) and t for t in tc):
            sales["topCategories"] = tc[:3]
        else:
            rep.skipped.append("sales.topCategories: 순판매(net)를 함께 갱신할 때만 받아요")


def merge_blogs(site, m, rep, opt):
    if not isinstance(m, dict):
        if m is not None:
            rep.skipped.append("blogs: 객체가 아니에요")
        return
    blogs = {b["id"]: b for b in site.get("blogs", [])}
    labels = {"neighbors": "이웃", "posts": "글", "views": "방문자"}
    for bid, vals in m.items():
        path = f"blogs.{bid}"
        if bid not in blogs:
            rep.skipped.append(f"{path}: 사이트에 없는 블로그예요 ({', '.join(blogs)})")
            continue
        if not isinstance(vals, dict):
            rep.skipped.append(f"{path}: 객체가 아니에요")
            continue
        if vals.get("basis") != "naver-blog-public":
            rep.skipped.append(f"{path}: basis는 naver-blog-public(공개 화면)이어야 해요 ({vals.get('basis')})")
            continue
        if not check_head(rep, path, vals, None):
            continue
        b = blogs[bid]
        dates, bases = b.setdefault("asOf", {}), b.setdefault("basis", {})
        for k, label in labels.items():
            v = vals.get(k)
            if v is None:
                continue   # 이번에 안 본 값은 숫자도 기준일도 그대로
            if not int_ok(v):
                rep.skipped.append(f"{path}.{k}: 0 이상의 정수여야 해요 ({v!r})")
                continue
            v, old, was = int(v), b.get(k), dates.get(k) or b.get("statsAsOf")
            if was and vals["asOf"] < was:
                rep.skipped.append(f"{path}.{k}: 이미 더 최신 값이 있어요 ({was} > {vals['asOf']})")
                continue
            changed, ok = basis_change(rep, opt, f"{path}.{k}", bases.get(k), vals["basis"], [(label, old, v)])
            if not ok or (not changed and not guard(rep, opt, path, [(k, old, v)])):
                continue
            if not changed:
                log_change(rep, f"{bid} {label}", old, v, vals["asOf"])
            b[k], dates[k], bases[k] = v, vals["asOf"], vals["basis"]
        # statsAsOf(옛 칸)는 가장 오래된 기준일로만 남겨요
        if dates:
            b["statsAsOf"] = min(dates.values())


# ---------- 캡처 ----------
def to_jpeg(src, dest, max_w):
    from PIL import Image
    im = Image.open(src).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    im.save(dest, quality=86)
    return im


def image_thumb(src_jpg, dest):
    """화면 캡처 이미지의 왼쪽 위(블로그 이름·제목이 보이는 자리)를 카드용으로 잘라요."""
    from PIL import Image
    im = Image.open(src_jpg)
    w = min(im.width, 900)
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width != w else im
    im.crop((0, 0, w, min(im.height, round(w / 1.5)))).save(dest, quality=85)


def find_post(blog, keyword, captured, hint):
    """사이드카에 글 정보가 있으면 그걸, 없으면 블로그 RSS에서 키워드가 다 들어간 최근 글을 찾아요."""
    if hint.get("postUrl"):
        return {"url": hint["postUrl"], "title": hint.get("title") or keyword, "date": hint.get("postDate", "")}
    kw = SC.squash(keyword)
    best = None
    for p in SC.rss_posts(blog):
        if p["date"] > captured[:10]:
            continue
        if all(ch in SC.squash(p["title"]) for ch in kw):
            if best is None or p["date"] > best["date"]:
                best = p
    return best


def make_view(path, ext, slug, blog, mobile, names, title, apply):
    """캡처 파일 하나 → 사이트용 이미지. 내 블로그가 안 보이는 PDF는 None."""
    if ext == "pdf":
        pages = SC.pdf_pages_text(path)
        ns = list(names.get(blog, [blog]))
        if title:
            ns += [SC.squash(title)[:12], SC.squash(title)[-12:]]
        hits = SC.find_hits(pages, {blog: ns})
        if not hits:
            return None
        show = sorted({1, hits[blog][0][0]})
        if apply:
            shutil.copyfile(path, os.path.join(SD.PDF_DIR, slug + ".pdf"))
            subprocess.run([SC.TOOL_BIN, "render", path, os.path.join(SD.CAP_DIR, slug), ",".join(map(str, show)),
                            "4200" if mobile else "1500"], check=True, capture_output=True)
            if mobile:
                for n in show:
                    SC.trim_mobile(os.path.join(SD.CAP_DIR, f"{slug}-p{n}.jpg"))
        return {"slug": slug, "pages": show, "pdf": True}
    if apply:
        to_jpeg(path, os.path.join(SD.CAP_DIR, f"{slug}-p1.jpg"), 1100 if mobile else 1500)
    return {"slug": slug, "pages": [1], "pdf": False}


RANK_SLOTS = {"30m": "30분 뒤", "1d": "1일 뒤"}


def read_rank_checks(folder, rep):
    """발행 뒤 상위노출 확인 기록(글 하나 = 파일 하나) → {캡처 파일 이름: 기록}. 기록 자체는 공개하지 않아요."""
    out = {}
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if not f.endswith(".json"):
            continue
        try:
            d = json.load(open(os.path.join(folder, f), encoding="utf-8"))
            blog, url, checks = d["blog"], d["postUrl"], d["checks"]
            if d.get("type") != "rank-check" or not isinstance(checks, list):
                raise ValueError("type 또는 checks")
            if not re.fullmatch(r"https://blog\.naver\.com/" + re.escape(blog) + r"/\d+", url):
                raise ValueError("postUrl")
            tally = {}
            for c in checks:
                if c["slot"] not in RANK_SLOTS or not isinstance(c["exposed"], bool):
                    raise ValueError("slot 또는 exposed")
                n = tally.setdefault(c["slot"], [0, 0])
                n[0] += c["exposed"]; n[1] += 1
                if c.get("file"):
                    out[SC.nfc(c["file"])] = {"exposed": c["exposed"], "keyword": c["keyword"], "blog": blog, "postUrl": url,
                                              "title": d.get("title", ""), "postDate": str(d.get("publishedAt", ""))[:10]}
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            rep.skipped.append(f"확인 기록 {f}: 형식이 달라요 ({e})")
            continue
        rep.reference.append(f"상위노출 확인 · {d.get('title') or url}: " + (" · ".join(
            f"{RANK_SLOTS[k]} {tally[k][0]}/{tally[k][1]}개 노출" for k in RANK_SLOTS if k in tally) or "아직 확인 전"))
    return out


def merge_captures(site, cap_dir, sidecar, rep, apply, ranks=None):
    files = sorted(f for f in os.listdir(cap_dir) if not f.startswith(".")) if os.path.isdir(cap_dir) else []
    hints = {}
    for h in sidecar if isinstance(sidecar, list) else []:
        if isinstance(h, dict) and h.get("file"):
            hints[SC.nfc(h["file"])] = h
    ranks = ranks or {}
    blogs = {b["id"]: b for b in site.get("blogs", [])}
    names = {b["id"]: [b["name"], b["id"]] + (site.get("captureAliases") or {}).get(b["id"], []) for b in blogs.values()}
    caps = site.setdefault("captures", [])
    used = []
    if files:
        SC.ensure_tool()
    for f in files:
        fn = SC.nfc(f)
        m = CAPTURE_RE.match(fn)
        if not m:
            rep.skipped.append(f"캡처 {fn}: 파일 이름 규칙이 달라요 (YYYY-MM-DD_블로그아이디_키워드[_pc|_mobile].png)")
            continue
        blog, kw, ext = m["blog"], m["kw"].strip(), m["ext"].lower().replace("jpeg", "jpg")
        if blog not in blogs:
            rep.skipped.append(f"캡처 {fn}: 사이트에 없는 블로그예요 ({blog})")
            continue
        try:
            d = dt.datetime.strptime(m["date"] + (m["hm"] or ""), "%Y-%m-%d%H%M" if m["hm"] else "%Y-%m-%d")
        except ValueError:
            rep.skipped.append(f"캡처 {fn}: 날짜가 이상해요")
            continue
        captured = SD.fmt_time(d) if m["hm"] else m["date"]
        mobile = (m["dev"] or "pc").lower() == "mobile"
        label = "모바일" if mobile else "PC"
        rank = ranks.get(fn)
        if rank and (rank["blog"] != blog or SC.squash(str(rank["keyword"])) != SC.squash(kw)):
            rep.held.append(f"캡처 {fn}: 확인 기록의 블로그·키워드와 파일 이름이 달라요")
            continue
        if rank and not rank["exposed"]:
            rep.held.append(f"캡처 {fn}: 노출되지 않았다고 기록된 화면이라 올리지 않아요")
            continue
        if ext != "pdf" and not rank:
            rep.held.append(f"캡처 {fn}: 노출 확인 기록이 없어요 (inbox/rank_checks 확인)")
            continue
        hint = hints.get(fn) or rank or {}
        path = os.path.join(cap_dir, f)
        key = (SC.squash(kw), blog)
        entry = next((c for c in caps if (SC.squash(c["keyword"]), c["blog"]) == key), None)

        if entry and rank and entry.get("postUrl") and entry["postUrl"] != rank["postUrl"]:
            rep.held.append(f"캡처 {fn}: 이 키워드에는 이미 다른 글의 카드가 있어요 — 새 글로 바꿀지 확인 필요")
            continue
        if entry:
            views = entry.get("views") or [dict({"label": "PC", "slug": entry["slug"], "pages": entry["pages"],
                                                 "captured": entry["captured"], "source": entry.get("source", "")},
                                                **({"noPdf": True} if entry.get("noPdf") else {}))]
            if any(v.get("label") == label for v in views):
                # 같은 키워드·같은 화면을 다시 찍음 → 여전히 노출 중이라는 확인으로 기록
                if entry.get("checkedAt", "") < m["date"]:
                    entry["checkedAt"] = m["date"]
                rep.applied.append(f"{kw} ({blog}): {m['date']} 다시 확인 → '노출 중' 표시")
                used.append(f)
                continue
            slug = entry["slug"] + ("-m" if mobile else "-pc")
            v = make_view(path, ext, slug, blog, mobile, names, entry.get("title") if entry.get("postUrl") else "", apply)
            if not v:
                rep.skipped.append(f"캡처 {fn}: PDF에서 {blog} 글을 찾지 못했어요")
                continue
            new = {"label": label, "slug": slug, "pages": v["pages"], "captured": captured, "source": fn}
            if not v["pdf"]:
                new["noPdf"] = True
            entry["views"] = sorted(views + [new], key=lambda x: x["label"] != "PC")
            rep.applied.append(f"{kw} ({blog}): {label} 캡처 추가 → PC·모바일 함께 보기")
            used.append(f)
            continue

        post = find_post(blog, kw, captured, hint)
        slug = SC.slug_for(kw, d)
        while any(c["slug"] == slug for c in caps):
            slug += "x"
        v = make_view(path, ext, slug, blog, mobile, names, post["title"] if post else "", apply)
        if not v:
            rep.skipped.append(f"캡처 {fn}: PDF에서 {blog} 글을 찾지 못했어요")
            continue
        new = {
            "slug": slug, "keyword": kw, "blog": blog,
            "title": post["title"] if post else (hint.get("title") or kw),
            "postUrl": post["url"] if post else "",
            "postDate": (post.get("date") or "") if post else "",
            "captured": captured, "pages": v["pages"],
            "note": "" if post else "글 링크 확인 필요", "source": fn,
        }
        if not v["pdf"]:
            new["noPdf"] = True
        if apply:
            thumb = os.path.join(SD.CAP_DIR, f"{slug}-thumb.jpg")
            if v["pdf"]:
                ns = SC.needles_for(names.get(blog, [blog])) + ([post["title"][:14]] if post else [])
                r = subprocess.run([SC.TOOL_BIN, "crop", os.path.join(SD.PDF_DIR, slug + ".pdf"), "|".join(ns), thumb, "900"],
                                   capture_output=True, text=True)
                if r.returncode == 0:
                    new["thumb"] = f"assets/captures/{slug}-thumb.jpg"
            else:
                image_thumb(os.path.join(SD.CAP_DIR, f"{slug}-p1.jpg"), thumb)
                new["thumb"] = f"assets/captures/{slug}-thumb.jpg"
        caps.append(new)
        rep.applied.append(f"새 상위노출: {kw} ({blog}, {label}, {captured})" + ("" if post else " — 글 링크 확인 필요"))
        used.append(f)
    caps.sort(key=lambda c: c["captured"], reverse=True)
    return used


def main():
    argv = sys.argv[1:]
    apply = "--apply" in argv
    accept = argv[argv.index("--accept-basis") + 1] if "--accept-basis" in argv[:-1] else ""
    opt = {"force": "--force" in argv, "accept": [a.strip() for a in accept.split(",") if a.strip()]}
    base = handoff_dir(argv)
    inbox, outbox = os.path.join(base, "inbox"), os.path.join(base, "outbox")
    if not os.path.isdir(inbox):
        sys.exit(f"핸드오프 폴더를 못 찾았어요: {inbox}")
    rep = Report()
    site = SD.load()

    metrics, mpath = {}, os.path.join(inbox, "metrics.json")
    if os.path.exists(mpath):
        try:
            metrics = json.load(open(mpath, encoding="utf-8"))
        except ValueError as e:
            rep.skipped.append(f"metrics.json: JSON으로 읽을 수 없어요 ({e})")
            metrics = {}
        if metrics and metrics.get("schemaVersion") != SD.METRICS_VERSION:
            rep.skipped.append(f"metrics.json: schemaVersion은 {SD.METRICS_VERSION}여야 해요 — 수치는 반영하지 않았어요")
            metrics = {"captures": metrics.get("captures")}
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    merge_sales(site, metrics.get("sales"), rep, opt, ledger)
    merge_blogs(site, metrics.get("blogs"), rep, opt)
    used = merge_captures(site, os.path.join(inbox, "captures"), metrics.get("captures"), rep, apply,
                          read_rank_checks(os.path.join(inbox, "rank_checks"), rep))

    when = SD.now().strftime("%Y-%m-%d %H:%M")
    if apply and rep.applied:
        SD.save(site)
    if apply and rep.reference:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "w", encoding="utf-8") as f:
            json.dump(ledger, f, ensure_ascii=False, indent=2)
    problems = SD.validate(site, check_files=apply)
    if problems:
        rep.skipped += [f"검사: {p}" for p in problems]
    text = rep.md(when, apply)
    print(text)
    if not apply:
        print("(미리보기예요. 반영하려면 --apply)")
        return
    os.makedirs(outbox, exist_ok=True)
    stamp = SD.now().strftime("%Y-%m-%d_%H%M")
    open(os.path.join(outbox, f"report_{stamp}.md"), "w", encoding="utf-8").write(text + "\n")
    shutil.copyfile(SD.SITE_JSON, os.path.join(outbox, "site.json"))
    # 다 쓴 inbox 파일은 archive/날짜/ 로 옮겨요 (형식이 틀려 건너뛴 파일은 inbox에 남겨 다시 고칠 수 있게)
    arch = os.path.join(base, "archive", stamp)
    moved = 0
    if os.path.exists(mpath) and metrics:
        os.makedirs(arch, exist_ok=True)
        shutil.move(mpath, os.path.join(arch, "metrics.json"))
        moved += 1
    for f in used:
        os.makedirs(os.path.join(arch, "captures"), exist_ok=True)
        shutil.move(os.path.join(inbox, "captures", f), os.path.join(arch, "captures", f))
        moved += 1
    print(f"보고서: outbox/report_{stamp}.md · 옮긴 파일 {moved}개 → archive/{stamp}/")
    print("다음: 사용자 확인 후 사이트 올리기(git push)")


if __name__ == "__main__":
    main()
