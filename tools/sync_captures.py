#!/usr/bin/env python3
"""상위노출 캡처 PDF 폴더 → 포트폴리오 데이터 동기화

iCloud '블로그 사진편집' 폴더에서 "<키워드> _ 네이버 검색.pdf" 형식 파일만 읽어서
  1) 내 블로그(이름)가 나오는 쪽을 찾고
  2) 캡처 시각(파일 생성 시각, 한국 시간)과 키워드를 뽑고
  3) assets/pdfs, assets/captures 에 PDF와 JPG를 넣고
  4) assets/data.js 의 captures 목록에 추가해요.

이미 들어간 키워드는 건너뛰고(다른 기기 캡처가 새로 있으면 합치고),
같은 키워드의 PC·모바일 캡처는 한 카드로 합쳐요(views). 파일 이름 끝 'PC'·'모바일' 또는 PDF 주소로 구분해요.
 내 블로그가 안 보이는 PDF는 넣지 않고 보고만 해요.
다른 PDF(항공권 등)는 파일 이름 형식이 달라서 아예 열지 않아요.

  python3 tools/sync_captures.py            # 미리보기(바뀌는 것만 출력)
  python3 tools/sync_captures.py --apply    # 실제 반영
"""
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs/블로그 사진편집")
DATA_JS = os.path.join(ROOT, "assets", "data.js")
PDF_DIR = os.path.join(ROOT, "assets", "pdfs")
CAP_DIR = os.path.join(ROOT, "assets", "captures")
TOOL_SRC = os.path.join(ROOT, "tools", "pdftool.swift")
TOOL_BIN = os.path.join(ROOT, "tools", ".pdftool")  # 컴파일 결과 (git에는 안 올림)
NAME_RE = re.compile(r"^(?P<kw>.+?) _ 네이버 ?(?P<kind>블로그 ?검색|검색)(?P<mobile> 모바일)?\.pdf$")
KST = dt.timezone(dt.timedelta(hours=9))


def nfc(s):
    return unicodedata.normalize("NFC", s)


def squash(s):
    return re.sub(r"\s+", "", nfc(s)).lower()


# ---------- data.js 읽기/쓰기 ----------
def load_data():
    src = open(DATA_JS, encoding="utf-8").read()
    m = re.search(r"\n  captures: (\[.*?\n  \])", src, re.S)
    if not m:
        sys.exit("data.js에서 captures 목록을 찾지 못했어요")
    captures = json.loads(m.group(1))
    blogs = []
    for bm in re.finditer(r'id: "(?P<id>[^"]+)",\s*name: "(?P<name>[^"]+)"', src):
        blogs.append({"id": bm["id"], "name": bm["name"]})
    aliases = re.search(r"captureAliases: (\{.*?\})", src, re.S)
    alias_map = json.loads(aliases.group(1)) if aliases else {}
    return src, m, captures, blogs, alias_map


def save_data(src, m, captures):
    body = json.dumps(captures, ensure_ascii=False, indent=2).replace("\n", "\n  ")
    src = src[: m.start(1)] + body + src[m.end(1):]
    asof = dt.datetime.now(KST).strftime("%Y. %m. %d.")
    src = re.sub(r'asOf: "[^"]*"', f'asOf: "{asof}"', src, count=1)
    open(DATA_JS, "w", encoding="utf-8").write(src)


# ---------- PDF ----------
def ensure_tool():
    if not os.path.exists(TOOL_BIN) or os.path.getmtime(TOOL_BIN) < os.path.getmtime(TOOL_SRC):
        subprocess.run(["swiftc", "-O", TOOL_SRC, "-o", TOOL_BIN], check=True)


def pdf_pages_text(path):
    out = subprocess.run([TOOL_BIN, "text", path], capture_output=True, text=True, check=True).stdout
    parts = re.split(r"^=== PAGE (\d+) ===$", out, flags=re.M)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def printed_time(page1):
    """크롬으로 인쇄한 PDF 머리글의 '25. 9. 18. 오후 3:42'를 캡처 시각으로 써요."""
    m = re.search(r"(\d{2})\. (\d{1,2})\. (\d{1,2})\. (오전|오후) (\d{1,2}):(\d{2})", nfc(page1))
    if not m:
        return None
    y, mo, d, ap, h, mi = m.groups()
    h = int(h) % 12 + (12 if ap == "오후" else 0)
    return dt.datetime(2000 + int(y), int(mo), int(d), h, int(mi), tzinfo=KST)


def created_kst(path):
    st = os.stat(path)
    ts = getattr(st, "st_birthtime", st.st_mtime)
    return dt.datetime.fromtimestamp(ts, KST)


# ---------- RSS로 글 링크 찾기 ----------
_rss = {}


def rss_posts(blog_id):
    if blog_id not in _rss:
        try:
            raw = subprocess.run(["curl", "-sf", "--max-time", "15", f"https://rss.blog.naver.com/{blog_id}.xml"],
                                 capture_output=True, check=True).stdout
            root = ET.fromstring(raw)
            _rss[blog_id] = [
                {"title": nfc(i.findtext("title") or ""), "url": (i.findtext("link") or "").split("?")[0],
                 "date": dt.datetime.strptime(i.findtext("pubDate"), "%a, %d %b %Y %H:%M:%S %z").strftime("%Y.%m.%d")}
                for i in root.iter("item")
            ]
        except Exception as e:  # 네트워크 실패해도 캡처는 넣어요 (링크만 비움)
            print(f"  ! {blog_id} RSS를 못 읽었어요: {e}")
            _rss[blog_id] = []
    return _rss[blog_id]


def match_post(blog_id, keyword, snippet, captured):
    """키워드 글자와 캡처 속 글자 조각이 가장 많이 겹치는 최근 글을 골라요."""
    kw = set(squash(keyword))
    snip = squash(snippet)
    best, best_score = None, 0.0
    for p in rss_posts(blog_id):
        if p["date"] > captured.strftime("%Y.%m.%d"):
            continue  # 캡처 이후에 쓴 글은 제외
        t = squash(p["title"])
        kw_hit = sum(1 for c in kw if c in t) / max(len(kw), 1)
        sn_hit = sum(1 for c in set(t) if c in snip) / max(len(set(t)), 1)
        score = kw_hit * 0.6 + sn_hit * 0.4
        if score > best_score:
            best, best_score = p, score
    return best if best_score >= 0.75 else None


def needles_for(ns):
    """PDF 글자는 줄 끝에서 끊기기도 해서(예: '담요펭귄의 취/미로그') 앞부분도 함께 찾아요."""
    out = []
    for n in ns:
        out.append(n)
        if len(n) > 4:
            out.append(n[:4])
    return out


def slug_for(keyword, captured):
    h = hashlib.sha1(nfc(keyword).encode()).hexdigest()[:6]
    return f"kw-{captured.strftime('%Y%m%d')}-{h}"


# 파일 이름 끝의 "PC", "PC'", "(모바일)" 같은 표시는 키워드에서 떼고 기기 정보로 써요
DEV_RE = re.compile(r"\s*[\(\[]?\s*(PC|모바일)\s*[\)\]]?\s*['’`]*\s*$", re.I)


def split_kw(raw, mobile_flag):
    kw, dev = raw.strip(), None
    m = DEV_RE.search(kw)
    if m and m.start() > 0:
        dev = "pc" if m.group(1).lower() == "pc" else "mobile"
        kw = kw[: m.start()].strip()
    if mobile_flag:
        dev = "mobile"
    return kw, dev


def device_of(pages):
    """PDF 바닥글 주소가 m.search.naver.com 이면 모바일 화면이에요."""
    return "mobile" if any("m.search.naver.com" in nfc(t) for t in pages.values()) else "pc"


DEV_LABEL = {"pc": "PC", "mobile": "모바일"}


def trim_mobile(jpg):
    """모바일 검색 화면 캡처에서 내용이 있는 세로 띠만 남겨요 (머리글·바닥글 줄은 무시하고 판단)."""
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return
    im = Image.open(jpg).convert("L")
    w, h = im.size
    band = im.crop((0, int(h * .12), w, int(h * .92)))
    step = max(1, w // 600)
    busy = [x for x in range(0, w, step) if ImageStat.Stat(band.crop((x, 0, x + step, band.height))).stddev[0] > 12]
    if not busy:
        busy = [0, w - step]
    x0, x1 = max(0, busy[0] - w // 60), min(w, busy[-1] + step + w // 60)
    img = Image.open(jpg).convert("RGB")
    if x1 - x0 <= w * .8:  # 이미 꽉 찬 화면이면 자르지 않아요
        img = img.crop((x0, 0, x1, h))
    limit = 1100 if img.width < w * .8 else 1500
    if img.width > limit:
        img = img.resize((limit, round(img.height * limit / img.width)), Image.LANCZOS)
    img.save(jpg, quality=84)


def find_hits(pages, names):
    hits = {}
    for n, text in sorted(pages.items()):
        t = squash(text)  # PDF 글자는 줄바꿈으로 끊겨 있어서 공백을 다 지우고 찾아요
        for bid, ns in names.items():
            for nm in ns:
                i = t.find(squash(nm))
                if i >= 0:
                    hits.setdefault(bid, []).append((n, t[i: i + 200]))
                    break
    return hits


def main():
    apply = "--apply" in sys.argv
    src, m, captures, blogs, alias_map = load_data()
    # 검색 결과에는 블로그 이름이나 아이디(blog.naver.com ›아이디)가 보여요
    names = {b["id"]: [b["name"], b["id"]] + alias_map.get(b["id"], []) for b in blogs}
    by_key = {squash(c["keyword"]): c for c in captures}
    ensure_tool()

    # 키워드별로 PC·모바일 파일을 하나씩 골라요 (같은 기기면 통합검색 > 블로그검색)
    files = sorted(f for f in (nfc(x) for x in os.listdir(SRC_DIR)) if NAME_RE.match(f))
    groups = {}
    for f in files:
        g = NAME_RE.match(f)
        kw, hint = split_kw(g["kw"], g["mobile"])
        rank = 1 if "블로그" in g["kind"] else 0
        groups.setdefault(squash(kw), {"kw": kw, "files": []})["files"].append((rank, f, hint))

    _pages = {}

    def pages_of(f):
        if f not in _pages:
            try:
                _pages[f] = pdf_pages_text(os.path.join(SRC_DIR, f))
            except subprocess.CalledProcessError:
                _pages[f] = None
        return _pages[f]

    def view_for(f, blog, slug, title=""):
        """파일 하나 → 캡처 보기 한 벌 (내 블로그가 안 보이면 None).
        블로그 이름이 예전 닉네임이었을 때도 찾도록 글 제목 앞부분도 함께 찾아요."""
        pages = pages_of(f)
        if not pages:
            return None
        ns = list(names.get(blog, [blog]))
        if title and len(squash(title)) >= 10:
            ns += [squash(title)[:12], squash(title)[-12:]]  # 검색 결과에서 제목 글자가 섞여 나올 때가 있어 앞·뒤 둘 다
        hits = find_hits(pages, {blog: ns})
        if not hits:
            return None
        first_page = hits[blog][0][0]
        captured = printed_time(pages.get(1, "")) or created_kst(os.path.join(SRC_DIR, f))
        return {"slug": slug, "pages": sorted({1, first_page}), "first": first_page,
                "captured": captured.strftime("%Y. %m. %d. %H:%M"), "source": f}

    def render(view, mobile=False):
        path = os.path.join(SRC_DIR, view["source"])
        shutil.copyfile(path, os.path.join(PDF_DIR, view["slug"] + ".pdf"))
        # 모바일 화면은 인쇄하면 가운데 좁은 띠만 내용이라, 크게 찍은 뒤 양옆 여백을 잘라요
        subprocess.run([TOOL_BIN, "render", path, os.path.join(CAP_DIR, view["slug"]),
                        ",".join(map(str, view["pages"])), "4200" if mobile else "1500"], check=True, capture_output=True)
        if mobile:
            for n in view["pages"]:
                trim_mobile(os.path.join(CAP_DIR, f"{view['slug']}-p{n}.jpg"))

    known_posts = {squash(c["title"]): {"blog": c["blog"], "title": c["title"], "url": c["postUrl"], "date": c.get("postDate", "")}
                   for c in captures if c.get("postUrl") and len(squash(c["title"])) >= 16}

    added, merged, skipped_mine, not_found = [], [], [], []
    for key, grp in sorted(groups.items(), key=lambda x: x[1]["files"][0][1]):
        kw, flist = grp["kw"], sorted(grp["files"])
        # 기기 구분: 파일 이름 표시 → 없으면 PDF 주소로 (파일이 여러 개일 때만 열어봐요)
        if len(flist) > 1:
            flist = [(r, f, h or (device_of(pages_of(f)) if pages_of(f) else "pc")) for r, f, h in flist]
        best = {}
        for r, f, dev in flist:
            best.setdefault(dev or "pc", f)
        entry = by_key.get(key)

        if entry:
            skipped_mine.append(kw)
            if entry.get("views") or len(best) < 2:
                continue
            # 이미 있는 캡처에 다른 기기 캡처를 붙여요
            src_dev = next((d for d, f in best.items() if f == entry.get("source")), None)
            if src_dev is None:
                src_dev = next((h for _, f, h in flist if f == entry.get("source")), None) or "pc"
            other = "mobile" if src_dev == "pc" else "pc"
            if other not in best:
                continue
            v = view_for(best[other], entry["blog"], entry["slug"] + ("-m" if other == "mobile" else "-pc"),
                         entry["title"] if entry.get("postUrl") else "")
            if not v:
                print(f"  ({kw} {DEV_LABEL[other]} 캡처에는 내 블로그가 안 보여서 안 붙였어요)")
                continue
            base = {"slug": entry["slug"], "pages": entry["pages"], "captured": entry["captured"],
                    "source": entry.get("source", ""), "label": DEV_LABEL[src_dev]}
            v["label"] = DEV_LABEL[other]
            entry["views"] = sorted([base, {k: v[k] for k in ("label", "slug", "pages", "captured", "source")}],
                                    key=lambda x: x["label"] != "PC")
            merged.append(kw)
            print(f"~ {kw}  [{entry['blog']} · {DEV_LABEL[other]} {v['first']}쪽 · {v['captured']}] 캡처 합침")
            if apply:
                render(v, other == "mobile")
            continue

        # 새 키워드: 대표는 PC, 없으면 모바일
        order = [d for d in ("pc", "mobile") if d in best]
        main_dev = order[0]
        pages = pages_of(best[main_dev])
        if pages is None:
            not_found.append(f"{kw} (PDF를 열지 못함 — iCloud에서 아직 내려받지 않았을 수 있어요)")
            continue
        hits = find_hits(pages, names)
        if not hits and len(order) > 1:
            main_dev = order[1]
            pages = pages_of(best[main_dev])
            hits = find_hits(pages, names) if pages else {}
        known = None
        if not hits:
            # 블로그 이름이 예전 닉네임이라 안 잡힐 때: 이미 아는 내 글 제목으로 찾아요
            for d in order:
                pg = pages_of(best[d])
                if not pg:
                    continue
                for t, k in known_posts.items():
                    hh = find_hits(pg, {k["blog"]: [t[:12], t[-12:]]})
                    if hh:
                        main_dev, pages, hits, known = d, pg, hh, k
                        break
                if hits:
                    break
        if not hits:
            not_found.append(kw)
            continue
        bid = max(hits, key=lambda b: (-hits[b][0][0], len(hits[b])))  # 가장 앞쪽 쪽에 나온 블로그
        first_page, snippet = hits[bid][0]
        captured = printed_time(pages.get(1, "")) or created_kst(os.path.join(SRC_DIR, best[main_dev]))
        post = known or match_post(bid, kw, snippet, captured)
        slug = slug_for(kw, captured)
        mv = {"slug": slug, "pages": sorted({1, first_page}), "first": first_page,
              "captured": captured.strftime("%Y. %m. %d. %H:%M"), "source": best[main_dev]}
        entry = {
            "slug": slug, "keyword": kw, "blog": bid,
            "title": post["title"] if post else kw,
            "postUrl": post["url"] if post else "",
            "postDate": post["date"] if post else "",
            "captured": mv["captured"],
            "pages": mv["pages"],
            "note": "" if post else "글 링크 확인 필요",
            "source": mv["source"],
        }
        extra = None
        for d in order:
            if d != main_dev:
                extra = view_for(best[d], bid, slug + ("-m" if d == "mobile" else "-pc"), post["title"] if post else "")
                if extra:
                    extra["label"] = DEV_LABEL[d]
        if extra:
            mv["label"] = DEV_LABEL[main_dev]
            entry["views"] = sorted([{k: x[k] for k in ("label", "slug", "pages", "captured", "source")} for x in (mv, extra)],
                                    key=lambda x: x["label"] != "PC")
        added.append(entry)
        both = f" + {extra['label']} {extra['first']}쪽" if extra else ""
        print(f"+ {kw}  [{bid} · {DEV_LABEL[main_dev]} {first_page}쪽{both} · {entry['captured']}]  →  {entry['title'] if post else '(글 링크 못 찾음)'}")
        if apply:
            render(mv, main_dev == "mobile")
            if extra:
                render(extra, extra["label"] == "모바일")

    print(f"\n새로 추가 {len(added)}건 · PC/모바일 합침 {len(merged)}건 · 이미 있음 {len(skipped_mine)}건 · 내 블로그 안 보임 {len(not_found)}건")
    for k in not_found:
        print(f"  - {k}")

    # 카드 썸네일: 검색 결과에서 내 글 부분만 잘라 블로그 이름에 형광펜 표시
    captures = sorted(captures + added, key=lambda c: c["captured"], reverse=True)
    thumbs_made, thumbs_failed = 0, []
    for c in captures:
        out = os.path.join(CAP_DIR, f"{c['slug']}-thumb.jpg")
        if (c.get("thumb") and os.path.exists(out)) or c.get("noThumb"):  # noThumb: 자동으로 잘 안 잘려서 첫 화면을 그대로 써요
            continue
        if not apply:
            thumbs_made += 1
            continue
        pdf = os.path.join(PDF_DIR, c["slug"] + ".pdf")
        ns = needles_for(names.get(c["blog"], [c["blog"]]))
        if c.get("postUrl") and c.get("title"):
            ns.append(c["title"][:14])  # 예전 닉네임이라 이름이 안 잡히면 글 제목으로
        r = subprocess.run([TOOL_BIN, "crop", pdf, "|".join(ns), out, "900"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            c["thumb"] = f"assets/captures/{c['slug']}-thumb.jpg"
            thumbs_made += 1
        else:
            c.pop("thumb", None)
            thumbs_failed.append(c["keyword"])
    print(f"썸네일 {'만듦' if apply else '만들 예정'} {thumbs_made}건" + (f" · 못 만듦 {len(thumbs_failed)}건 (첫 화면으로 대신 보여줘요): {', '.join(thumbs_failed)}" if thumbs_failed else ""))

    if apply and (added or merged or thumbs_made):
        save_data(src, m, captures)
        print("data.js 갱신 완료")
    elif not apply:
        print("(미리보기예요. 반영하려면 --apply)")


if __name__ == "__main__":
    main()
