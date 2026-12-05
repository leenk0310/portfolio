#!/usr/bin/env python3
"""상위노출 캡처 PDF 폴더 → 포트폴리오 데이터 동기화

iCloud '블로그 사진편집' 폴더에서 "<키워드> _ 네이버 검색.pdf" 형식 파일만 읽어서
  1) 내 블로그(이름)가 나오는 쪽을 찾고
  2) 캡처 시각(파일 생성 시각, 한국 시간)과 키워드를 뽑고
  3) assets/pdfs, assets/captures 에 PDF와 JPG를 넣고
  4) assets/data.js 의 captures 목록에 추가해요.

이미 들어간 키워드는 건너뛰고, 내 블로그가 안 보이는 PDF는 넣지 않고 보고만 해요.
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


def main():
    apply = "--apply" in sys.argv
    src, m, captures, blogs, alias_map = load_data()
    # 검색 결과에는 블로그 이름이나 아이디(blog.naver.com ›아이디)가 보여요
    names = {b["id"]: [b["name"], b["id"]] + alias_map.get(b["id"], []) for b in blogs}
    have = {squash(c["keyword"]) for c in captures}
    ensure_tool()

    files = sorted(f for f in (nfc(x) for x in os.listdir(SRC_DIR)) if NAME_RE.match(f))
    # 같은 키워드 파일이 여러 개면 통합검색(PC) > 블로그검색 > 모바일 순으로 하나만
    by_kw = {}
    for f in files:
        g = NAME_RE.match(f)
        kw = g["kw"].strip()
        rank = (1 if "블로그" in g["kind"] else 0) + (2 if g["mobile"] else 0)
        if squash(kw) not in by_kw or rank < by_kw[squash(kw)][0]:
            by_kw[squash(kw)] = (rank, kw, f)

    added, skipped_mine, not_found = [], [], []
    for key, (_, kw, f) in sorted(by_kw.items(), key=lambda x: x[1][2]):
        if key in have:
            skipped_mine.append(kw)
            continue
        path = os.path.join(SRC_DIR, f)
        try:
            pages = pdf_pages_text(path)
        except subprocess.CalledProcessError:
            not_found.append(f"{kw} (PDF를 열지 못함 — iCloud에서 아직 내려받지 않았을 수 있어요)")
            continue
        hits = {}
        for n, text in pages.items():
            t = squash(text)  # PDF 글자는 줄바꿈으로 끊겨 있어서 공백을 다 지우고 찾아요
            for bid, ns in names.items():
                for nm in ns:
                    i = t.find(squash(nm))
                    if i >= 0:
                        hits.setdefault(bid, []).append((n, t[i: i + 200]))
                        break
        if not hits:
            not_found.append(kw)
            continue
        bid = max(hits, key=lambda b: (-hits[b][0][0], len(hits[b])))  # 가장 앞쪽 쪽에 나온 블로그
        first_page, snippet = hits[bid][0]
        show = sorted({1, first_page})
        captured = printed_time(pages.get(1, "")) or created_kst(path)
        post = match_post(bid, kw, snippet, captured)
        slug = slug_for(kw, captured)
        entry = {
            "slug": slug, "keyword": kw, "blog": bid,
            "title": post["title"] if post else kw,
            "postUrl": post["url"] if post else "",
            "postDate": post["date"] if post else "",
            "captured": captured.strftime("%Y. %m. %d. %H:%M"),
            "pages": show,
            "note": "" if post else "글 링크 확인 필요",
            "source": f,
        }
        added.append(entry)
        print(f"+ {kw}  [{bid} · {first_page}쪽 · {entry['captured']}]  →  {entry['title'] if post else '(글 링크 못 찾음)'}")
        if apply:
            shutil.copyfile(path, os.path.join(PDF_DIR, slug + ".pdf"))
            subprocess.run([TOOL_BIN, "render", path, os.path.join(CAP_DIR, slug), ",".join(map(str, show)), "1500"],
                           check=True, capture_output=True)

    print(f"\n새로 추가 {len(added)}건 · 이미 있음 {len(skipped_mine)}건 · 내 블로그 안 보임 {len(not_found)}건")
    for k in not_found:
        print(f"  - {k}")

    # 카드 썸네일: 검색 결과에서 내 글 부분만 잘라 블로그 이름에 형광펜 표시
    captures = sorted(captures + added, key=lambda c: c["captured"], reverse=True)
    thumbs_made, thumbs_failed = 0, []
    for c in captures:
        out = os.path.join(CAP_DIR, f"{c['slug']}-thumb.jpg")
        if c.get("thumb") and os.path.exists(out):
            continue
        if not apply:
            thumbs_made += 1
            continue
        pdf = os.path.join(PDF_DIR, c["slug"] + ".pdf")
        r = subprocess.run([TOOL_BIN, "crop", pdf, "|".join(needles_for(names.get(c["blog"], [c["blog"]]))), out, "900"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            c["thumb"] = f"assets/captures/{c['slug']}-thumb.jpg"
            thumbs_made += 1
        else:
            c.pop("thumb", None)
            thumbs_failed.append(c["keyword"])
    print(f"썸네일 {'만듦' if apply else '만들 예정'} {thumbs_made}건" + (f" · 못 만듦 {len(thumbs_failed)}건 (첫 화면으로 대신 보여줘요): {', '.join(thumbs_failed)}" if thumbs_failed else ""))

    if apply and (added or thumbs_made):
        save_data(src, m, captures)
        print("data.js 갱신 완료")
    elif not apply:
        print("(미리보기예요. 반영하려면 --apply)")


if __name__ == "__main__":
    main()
