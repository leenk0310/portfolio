"""사이트 데이터(data/site.json) 읽기·검사·저장 — 모든 도구가 이 파일을 거쳐요.

사이트는 data/site.json 하나만 읽어요. 숫자·목록을 바꾸려면 이 파일만 고치면 되고,
도구로 고칠 때는 save()가 형식을 검사한 뒤에만 저장해요(문제가 있으면 저장하지 않음).
"""
import datetime as dt
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_JSON = os.path.join(ROOT, "data", "site.json")
CAP_DIR = os.path.join(ROOT, "assets", "captures")
PDF_DIR = os.path.join(ROOT, "assets", "pdfs")
KST = dt.timezone(dt.timedelta(hours=9))
SCHEMA_VERSION = 1          # data/site.json 형식
METRICS_VERSION = 2         # inbox/metrics.json 형식 (docs/data-spec.md)

# 판매 플랫폼: key → (화면 이름, 숫자 공개 여부)
# 공개 불가 플랫폼(운영정책상 통계 외부 공개 금지)은 이름과 안내 문구만 남고,
# 금액·주문·클릭·전환율 어떤 숫자도 site.json에 들어갈 수 없어요 (validate가 막아요).
PLATFORMS = {
    "myrealtrip": ("마이리얼트립", True),
    "sesigan": ("세시간전", True),
    "shoppingconnect": ("네이버 쇼핑커넥트", False),
    "coupang": ("쿠팡 파트너스", False),
}
PRIVATE_NOTE = "규정상 수치 공개 불가"
NUMBER_FIELDS = ("sales", "orders", "clicks", "rate")

# 집계 기준(basis): 같은 이름의 숫자라도 기준이 다르면 다른 숫자예요. 기준이 바뀌면 사람이 확인해야 반영돼요.
BASES = {
    "mrt-order-export-net": "주문일괄다운 엑셀 · 취소·환불을 뺀 순판매금액과 예약 수",
    "sesigan-expected-net": "예상 수익 현황 · 정상 건의 판매금액 합과 건수",
    "mrt-mylinks-cumulative": "마이링크 성과 · 링크 생성일부터 누적, 거래액은 취소·환불 포함",
    "sesigan-dashboard": "세시간전 성과 화면 · 전체 건수(취소 포함)·정상 건수·누적 클릭·수익대상 금액",
    "naver-blog-public": "로그인하지 않은 블로그 공개 화면",
    "naver-blog-admin": "블로그 관리자 화면 (비공개 글 포함)",
    "legacy-unverified": "v1 때 넣은 값 (출처 기록 없음)",
}
NET_BASIS = {"myrealtrip": "mrt-order-export-net", "sesigan": "sesigan-expected-net"}
# 전환율 = 취소를 포함한 예약 ÷ 클릭 (글이 예약까지 이어졌는지를 보는 값이라 취소를 빼지 않아요)
CONVERSION_BASIS = {"myrealtrip": "mrt-mylinks-cumulative", "sesigan": "sesigan-dashboard"}
BLOG_BASES = ("naver-blog-public", "naver-blog-admin", "legacy-unverified")
BLOG_FIELDS = ("neighbors", "posts", "views")
# 공개 파일(site.json)에 절대 들어가면 안 되는 참고값 이름
REFERENCE_ONLY = ("grossSales", "bookings", "eligibleAmount", "linkCount", "categories", "topLinks", "activity")


def url_ok(v):
    """출처 주소: https, 물음표·# 뒤 꼬리표 없음(파트너 번호 등이 섞이지 않게)"""
    return v is None or bool(re.match(r"^https://[^\s?#]+$", str(v)))


def sync_sales_asof(sales):
    """sales.asOf = 판매금액 기준일 중 가장 오래된 날 (합계를 실제보다 최신처럼 보이지 않게)"""
    ds = [p["asOf"] for p in sales.get("platforms", []) if p.get("sales") is not None and p.get("asOf")]
    if ds:
        sales["asOf"] = min(ds)

# 블로그 말고 다른 채널. performance가 null이면 홈 소개에만 나오고, 채우면 "○○ 성과" 메뉴와 화면이 생겨요.
SOCIAL_KEYS = ("instagram", "threads")
THUMB_RE = re.compile(r"^assets/[\w/-]+\.(jpg|png|webp)$")

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATETIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}( \d{2}:\d{2})?$")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def now():
    return dt.datetime.now(KST)


def today():
    return now().strftime("%Y-%m-%d")


def fmt_time(d):
    """캡처 시각 형식: 2026-12-07 00:49"""
    return d.strftime("%Y-%m-%d %H:%M")


def load(path=SITE_JSON):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(site, path=SITE_JSON, touch=True, check_files=True):
    """검사를 통과해야만 저장해요. touch=True면 마지막 갱신일(updatedAt)을 오늘로 바꿔요."""
    if touch:
        site["updatedAt"] = today()
    problems = validate(site, check_files=check_files)
    if problems:
        raise SystemExit("site.json을 저장하지 않았어요 — 데이터 문제:\n" + "\n".join(" - " + p for p in problems))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(site, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def _num(v):
    return v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0)


def validate_social(social):
    """social[]: 인스타그램·스레드 등 (docs/data-spec.md 7장)"""
    if social is None:
        return []
    if not isinstance(social, list):
        return ["social은 목록([])이어야 해요"]
    p, seen = [], set()
    for i, ch in enumerate(social):
        if not isinstance(ch, dict) or ch.get("key") not in SOCIAL_KEYS:
            p.append(f"social[{i}]: key는 {', '.join(SOCIAL_KEYS)} 중 하나여야 해요"); continue
        w = f"social[{i}] {ch['key']}"
        if ch["key"] in seen:
            p.append(f"{w}: 같은 채널이 두 번 있어요")
        seen.add(ch["key"])
        if not ch.get("name"):
            p.append(f"{w}: name이 없어요")
        for a in ch.get("accounts") or []:
            if not isinstance(a, dict) or not a.get("id") or not a.get("url") or not url_ok(a["url"]):
                p.append(f"{w}: 계정에는 id와 꼬리표(?·#) 없는 https 주소가 있어야 해요"); continue
            if not _num(a.get("followers")):
                p.append(f"{w} {a['id']}: followers는 0 이상의 숫자 또는 null이어야 해요")
            if a.get("followers") is not None and not DATE_RE.match(str(a.get("asOf", ""))):
                p.append(f"{w} {a['id']}: 팔로워 수에는 asOf(YYYY-MM-DD)가 있어야 해요")
        vw = ch.get("views")
        if vw is not None and (not isinstance(vw, dict) or vw.get("value") is None or not _num(vw["value"])
                               or not vw.get("basis") or not DATE_RE.match(str(vw.get("asOf", "")))):
            p.append(f"{w}: views에는 0 이상의 숫자 value, basis, asOf(YYYY-MM-DD)가 있어야 해요")
        hits = ch.get("hits") or []
        if len(hits) > 3:
            p.append(f"{w}: hits는 3개까지만 보여요")
        for h in hits:
            if not isinstance(h, dict) or not h.get("title") or not h.get("url") or not url_ok(h["url"]):
                p.append(f"{w}: hits에는 title과 꼬리표 없는 https 주소가 있어야 해요"); continue
            if h.get("views") is None or not _num(h["views"]) or not DATE_RE.match(str(h.get("asOf", ""))):
                p.append(f"{w} {h['title']}: 조회수 views와 asOf(YYYY-MM-DD)가 있어야 해요")
            if h.get("thumb") and (not THUMB_RE.match(h["thumb"]) or not os.path.exists(os.path.join(ROOT, h["thumb"]))):
                p.append(f"{w} {h['title']}: 썸네일 파일이 없어요 ({h['thumb']})")
        pf = ch.get("performance")
        if pf is None:
            continue
        if not isinstance(pf, dict):
            p.append(f"{w}: performance는 객체({{}}) 또는 null이어야 해요"); continue
        if not DATE_RE.match(str(pf.get("asOf", ""))):
            p.append(f"{w}: performance.asOf는 YYYY-MM-DD 형식이어야 해요")
        if not pf.get("stats") and not pf.get("posts"):
            p.append(f"{w}: performance에는 stats나 posts가 하나 이상 있어야 해요 (없으면 null)")
        for st in pf.get("stats") or []:
            if not isinstance(st, dict) or not st.get("label") or st.get("value") is None or not _num(st["value"]):
                p.append(f"{w}: stats에는 label과 0 이상의 숫자 value가 있어야 해요"); continue
            if not st.get("basis"):
                p.append(f"{w} {st['label']}: 무엇을 어떻게 셌는지 basis를 적어야 해요")
        for po in pf.get("posts") or []:
            if not isinstance(po, dict) or not po.get("title") or not po.get("url") or not url_ok(po["url"]):
                p.append(f"{w}: posts에는 title과 꼬리표 없는 https 주소가 있어야 해요"); continue
            if po.get("date") and not DATE_RE.match(str(po["date"])):
                p.append(f"{w} {po['title']}: date는 YYYY-MM-DD 형식이어야 해요")
    return p


def validate(site, check_files=True):
    """문제 목록을 돌려줘요. 빈 목록이면 통과."""
    p = []
    if not isinstance(site, dict):
        return ["최상위가 객체({})가 아니에요"]
    if site.get("schemaVersion") != SCHEMA_VERSION:
        p.append(f"schemaVersion은 {SCHEMA_VERSION}이어야 해요")
    if not DATE_RE.match(str(site.get("updatedAt", ""))):
        p.append("updatedAt은 YYYY-MM-DD 형식이어야 해요")

    ids = set()
    for i, b in enumerate(site.get("blogs") or []):
        w = f"blogs[{i}]"
        if not isinstance(b, dict) or not b.get("id"):
            p.append(f"{w}: id가 없어요"); continue
        ids.add(b["id"])
        if not HEX_RE.match(str(b.get("color", ""))):
            p.append(f"{w} {b['id']}: color는 #rrggbb 형식이어야 해요")
        for k in ("posts", "views", "neighbors"):
            if not _num(b.get(k)):
                p.append(f"{w} {b['id']}: {k}는 0 이상의 숫자 또는 null이어야 해요")
        if b.get("statsAsOf") is not None and not DATE_RE.match(str(b["statsAsOf"])):
            p.append(f"{w} {b['id']}: statsAsOf는 YYYY-MM-DD 형식이어야 해요")
        for k, v in (b.get("asOf") or {}).items():
            if k not in BLOG_FIELDS or not DATE_RE.match(str(v)):
                p.append(f"{w} {b['id']}: asOf.{k}는 YYYY-MM-DD 형식이어야 해요")
        for k, v in (b.get("basis") or {}).items():
            if k not in BLOG_FIELDS or v not in BLOG_BASES:
                p.append(f"{w} {b['id']}: basis.{k}가 정해진 기준이 아니에요 ({v})")

    sales = site.get("sales") or {}
    if sales.get("asOf") is not None and not DATE_RE.match(str(sales["asOf"])):
        p.append("sales.asOf는 YYYY-MM-DD 형식이어야 해요")
    for i, pl in enumerate(sales.get("platforms") or []):
        w = f"sales.platforms[{i}] {pl.get('key', '?')}"
        if pl.get("key") not in PLATFORMS:
            p.append(f"{w}: 알 수 없는 플랫폼이에요 ({', '.join(PLATFORMS)} 중 하나)")
            continue
        public = PLATFORMS[pl["key"]][1]
        if not public:
            leaked = [k for k in NUMBER_FIELDS if pl.get(k) is not None]
            leaked += [k for k in pl if k not in ("key", "name", "note", "public") and k not in NUMBER_FIELDS]
            if leaked or pl.get("public"):
                p.append(f"{w}: 공개 불가 플랫폼이라 숫자({', '.join(leaked) or 'public'})를 넣을 수 없어요")
        for k in NUMBER_FIELDS:
            if not _num(pl.get(k)):
                p.append(f"{w}: {k}는 0 이상의 숫자 또는 null이어야 해요")
        if not public:
            continue
        bad = [k for k in REFERENCE_ONLY if k in pl or (k != "bookings" and k in (pl.get("conversion") or {}))]
        if bad:
            p.append(f"{w}: 참고값({', '.join(bad)})은 공개 파일에 넣을 수 없어요")
        if pl.get("sales") is not None and pl.get("basis") != NET_BASIS[pl["key"]]:
            p.append(f"{w}: 판매금액의 basis는 {NET_BASIS[pl['key']]}여야 해요 ({pl.get('basis')})")
        if pl.get("sales") is not None and not DATE_RE.match(str(pl.get("asOf", ""))):
            p.append(f"{w}: asOf는 YYYY-MM-DD 형식이어야 해요")
        if not url_ok(pl.get("sourceUrl")):
            p.append(f"{w}: sourceUrl은 꼬리표(?·#) 없는 https 주소여야 해요")
        cv = pl.get("conversion")
        if cv is not None:
            if pl["key"] not in CONVERSION_BASIS or cv.get("basis") != CONVERSION_BASIS[pl["key"]]:
                p.append(f"{w}: 이 플랫폼·기준의 전환율은 공개하지 않아요")
            if not (isinstance(cv.get("bookings"), int) and isinstance(cv.get("clicks"), int) and 0 <= cv["bookings"] <= cv["clicks"] and cv["clicks"] > 0):
                p.append(f"{w}: 전환율의 예약·클릭 수가 이상해요")
            if not DATE_RE.match(str(cv.get("asOf", ""))) or not url_ok(cv.get("sourceUrl")):
                p.append(f"{w}: 전환율의 asOf·sourceUrl 형식이 달라요")

    p += validate_social(site.get("social"))

    slugs = set()
    for i, c in enumerate(site.get("captures") or []):
        w = f"captures[{i}] {c.get('keyword', '?')}"
        for k in ("slug", "keyword", "blog", "captured"):
            if not c.get(k):
                p.append(f"{w}: {k}가 없어요")
        slug = c.get("slug", "")
        if slug and not SLUG_RE.match(slug):
            p.append(f"{w}: slug는 영문 소문자·숫자·하이픈만 써요 ({slug})")
        if slug in slugs:
            p.append(f"{w}: slug가 겹쳐요 ({slug})")
        slugs.add(slug)
        if c.get("blog") and ids and c["blog"] not in ids:
            p.append(f"{w}: blogs에 없는 블로그예요 ({c['blog']})")
        if c.get("captured") and not DATETIME_RE.match(c["captured"]):
            p.append(f"{w}: captured는 'YYYY-MM-DD HH:MM' 또는 'YYYY-MM-DD' 형식이어야 해요")
        if c.get("postDate") and not DATE_RE.match(c["postDate"]):
            p.append(f"{w}: postDate는 YYYY-MM-DD 형식이어야 해요")
        if c.get("checkedAt") and not DATE_RE.match(c["checkedAt"]):
            p.append(f"{w}: checkedAt은 YYYY-MM-DD 형식이어야 해요")
        views = c.get("views") or [{"slug": slug, "pages": c.get("pages")}]
        for v in views:
            pages = v.get("pages")
            if not isinstance(pages, list) or not pages or not all(isinstance(n, int) and n >= 1 for n in pages):
                p.append(f"{w}: pages는 1 이상의 쪽 번호 목록이어야 해요")
                continue
            if check_files:
                for n in pages:
                    if not os.path.exists(os.path.join(CAP_DIR, f"{v.get('slug')}-p{n}.jpg")):
                        p.append(f"{w}: 이미지가 없어요 (assets/captures/{v.get('slug')}-p{n}.jpg)")
        if check_files and c.get("thumb") and not os.path.exists(os.path.join(ROOT, c["thumb"])):
            p.append(f"{w}: 썸네일 파일이 없어요 ({c['thumb']})")
    return p
