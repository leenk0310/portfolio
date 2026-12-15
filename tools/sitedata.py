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
SCHEMA_VERSION = 1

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
            if leaked or pl.get("public"):
                p.append(f"{w}: 공개 불가 플랫폼이라 숫자({', '.join(leaked) or 'public'})를 넣을 수 없어요")
        for k in NUMBER_FIELDS:
            if not _num(pl.get(k)):
                p.append(f"{w}: {k}는 0 이상의 숫자 또는 null이어야 해요")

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
