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
- 누적 숫자가 이전보다 10% 넘게 줄면 그 값만 보류하고 보고서에 적어요 (--force 로 반영).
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

    def md(self, when, applied):
        out = [f"# 반영 보고서 · {when}", "",
               "반영 완료" if applied else "미리보기 (아직 반영 안 함)", ""]
        for title, rows in (("반영한 것", self.applied), ("보류한 것 (확인 필요)", self.held),
                            ("건너뛴 것 (형식 문제)", self.skipped), ("비공개 처리", self.private)):
            out.append(f"## {title}")
            out += [f"- {r}" for r in rows] or ["- 없음"]
            out.append("")
        return "\n".join(out)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0


def check_drop(rep, label, old, new, force):
    """누적 값이 크게 줄었으면 보류. 반영해도 되면 True."""
    if old and new < old * (1 - DROP_LIMIT) and not force:
        rep.held.append(f"{label}: {old:,} → {new:,} (10% 넘게 줄어서 보류, 맞으면 --force)")
        return False
    return True


# ---------- 수치 ----------
def merge_sales(site, m, rep, force):
    if not isinstance(m, dict):
        if m is not None:
            rep.skipped.append("sales: 객체가 아니에요")
        return
    sales = site.setdefault("sales", {})
    plats = {p.get("key"): p for p in sales.setdefault("platforms", [])}
    for key, vals in m.items():
        if key in ("asOf", "topCategories"):
            continue
        if key not in SD.PLATFORMS:
            rep.skipped.append(f"sales.{key}: 모르는 플랫폼이에요 ({', '.join(SD.PLATFORMS)})")
            continue
        name, public = SD.PLATFORMS[key]
        if key not in plats:
            plats[key] = {"key": key, "name": name}
            sales["platforms"].append(plats[key])
        p = plats[key]
        if not public:
            # 숫자는 사이트로 가져오지 않아요 — 이름과 안내 문구만
            for k in SD.NUMBER_FIELDS:
                p.pop(k, None)
            p["note"] = SD.PRIVATE_NOTE
            rep.private.append(f"{name}: 받은 숫자는 사이트에 넣지 않았어요 (운영정책상 외부 공개 금지)")
            continue
        if not isinstance(vals, dict):
            rep.skipped.append(f"sales.{key}: 객체가 아니에요")
            continue
        for k in ("sales", "orders", "clicks"):
            v = vals.get(k)
            if v is None:
                continue
            if not is_num(v) or int(v) != v:
                rep.skipped.append(f"sales.{key}.{k}: 0 이상의 정수여야 해요 ({v!r})")
                continue
            v = int(v)
            if k != "clicks" and not check_drop(rep, f"{name} {k}", p.get(k), v, force):
                continue
            if p.get(k) != v:
                rep.applied.append(f"{name} {k}: {f"{p[k]:,}" if p.get(k) is not None else '없음'} → {v:,}")
            p[k] = v
        if p.get("clicks") and p.get("orders") is not None:
            p["rate"] = round(p["orders"] / p["clicks"] * 100, 1)
        p.pop("note", None)
    if SD.DATE_RE.match(str(m.get("asOf", ""))):
        sales["asOf"] = m["asOf"]
    elif "asOf" in m:
        rep.skipped.append("sales.asOf: YYYY-MM-DD 형식이어야 해요")
    tc = m.get("topCategories")
    if isinstance(tc, list) and all(isinstance(t, str) and t for t in tc):
        sales["topCategories"] = tc[:3]


def merge_blogs(site, m, rep, force):
    if not isinstance(m, dict):
        if m is not None:
            rep.skipped.append("blogs: 객체가 아니에요")
        return
    blogs = {b["id"]: b for b in site.get("blogs", [])}
    for bid, vals in m.items():
        if bid not in blogs:
            rep.skipped.append(f"blogs.{bid}: 사이트에 없는 블로그예요 ({', '.join(blogs)})")
            continue
        if not isinstance(vals, dict):
            rep.skipped.append(f"blogs.{bid}: 객체가 아니에요")
            continue
        b = blogs[bid]
        for k, label in (("neighbors", "이웃"), ("posts", "포스팅"), ("views", "방문자")):
            v = vals.get(k)
            if v is None:
                continue
            if not is_num(v) or int(v) != v:
                rep.skipped.append(f"blogs.{bid}.{k}: 0 이상의 정수여야 해요 ({v!r})")
                continue
            v = int(v)
            if not check_drop(rep, f"{bid} {label}", b.get(k), v, force):
                continue
            if b.get(k) != v:
                rep.applied.append(f"{bid} {label}: {f"{b[k]:,}" if b.get(k) is not None else '없음'} → {v:,}")
            b[k] = v
        if SD.DATE_RE.match(str(vals.get("asOf", ""))):
            b["statsAsOf"] = vals["asOf"]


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


def merge_captures(site, cap_dir, sidecar, rep, apply):
    files = sorted(f for f in os.listdir(cap_dir) if not f.startswith(".")) if os.path.isdir(cap_dir) else []
    hints = {}
    for h in sidecar if isinstance(sidecar, list) else []:
        if isinstance(h, dict) and h.get("file"):
            hints[SC.nfc(h["file"])] = h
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
        hint = hints.get(fn, {})
        path = os.path.join(cap_dir, f)
        key = (SC.squash(kw), blog)
        entry = next((c for c in caps if (SC.squash(c["keyword"]), c["blog"]) == key), None)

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
    apply, force = "--apply" in argv, "--force" in argv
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
        if metrics and metrics.get("schemaVersion") != SD.SCHEMA_VERSION:
            rep.skipped.append(f"metrics.json: schemaVersion은 {SD.SCHEMA_VERSION}이어야 해요 — 수치는 반영하지 않았어요")
            metrics = {"captures": metrics.get("captures")}
    merge_sales(site, metrics.get("sales"), rep, force)
    merge_blogs(site, metrics.get("blogs"), rep, force)
    used = merge_captures(site, os.path.join(inbox, "captures"), metrics.get("captures"), rep, apply)

    when = SD.now().strftime("%Y-%m-%d %H:%M")
    if apply and rep.applied:
        SD.save(site)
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
    print("다음: 사이트 올리기(git push)와 지인용 사이트 다시 만들기(tools/build_friends.py)")


if __name__ == "__main__":
    main()
