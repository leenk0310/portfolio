#!/usr/bin/env python3
"""다른 언어판을 만들어요.  python3 tools/build_lang.py          → ja/index.html
                          python3 tools/build_lang.py --check   → 번역이 빠진 글만 확인
원본은 index.html(한국어)이고, 번역은 i18n/<언어>.txt 에 '한국어 = 번역' 한 줄씩이에요.
index.html이나 번역을 고치면 다시 실행해요. 숫자는 data/site.json을 같이 읽어서 다시 만들지 않아도 바뀌어요."""
import html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://leenk0310.github.io/portfolio/'
HANGUL = re.compile('[가-힣]')
LANGS = {
    'ja': {
        'title': '韓国人旅行者の予約につながるコンテンツ | ブログ・Instagram・Threads',
        'description': '韓国の検索サイトNAVERでの上位表示、Instagramリール、Threads。韓国人旅行者に向けたコンテンツの実績をご覧いただき、お気軽にお問い合わせください。',
        'og_title': '韓国人旅行者の予約につながるコンテンツをつくります',
        'og_description': 'ブログ・Instagram・Threads コンテンツポートフォリオ',
        'app': 'コンテンツポートフォリオ',
        # 화면 설정: 일본 관련 키워드 먼저, 문의는 Gmail이나 쓰던 메일 앱으로, 숙박 협업과 거리가 먼 의료 글은 빼요
        'page': {'root': '../', 'mail': ['gmail', 'app'], 'firstBlog': 'travel24bella', 'season': '삿포로 쇼핑리스트',
                 'first': '일본|오사카|간사이|우메다|난바|교토|도쿄|후쿠오카|삿포로|홋카이도|오키나와|나고야',
                 'skip': '샘킴의원|달걀주사|편도부분절제술|지방흡입|울쎄라|리프팅'},
    },
}


def load(lang):
    out = {}
    for n, line in enumerate((ROOT / f'i18n/{lang}.txt').read_text(encoding='utf-8').split('\n'), 1):
        if not line.strip() or line.startswith('@'):
            continue
        k, sep, v = line.partition(' = ')
        if not sep or not v.strip():
            sys.exit(f'i18n/{lang}.txt {n}번째 줄 형식이 달라요: {line}')
        if k in out and out[k] != v:
            sys.exit(f'i18n/{lang}.txt {n}번째 줄: 같은 한국어에 번역이 두 개예요: {k}')
        out[k] = v
    return out


def data_strings(cfg):
    """site.json에서 화면에 나오는 한국어"""
    d = json.loads((ROOT / 'data/site.json').read_text(encoding='utf-8'))
    skip = re.compile(cfg['page']['skip'])
    out = []
    for b in d['blogs']:
        out += [b['name'], b['identity'], *b['tags']]
        for f in b['featured']:
            if not skip.search(f['title']):
                out += [f['title'], f['type'], f.get('badge')]
    out += d['sales']['topCategories']
    for p in d['sales']['platforms']:
        out += [p['name'], p.get('note')]
    for c in d['social']:
        out += [c['name'], (c.get('views') or {}).get('basis')]
        out += [a['about'] for a in c['accounts']]
        for h in c['hits']:
            out += [h['title'], h.get('topic'), h.get('viewsText')]
        p = c.get('performance') or {}
        out += [p.get('lead')] + [x.get(k) for x in p.get('stats', []) for k in ('label', 'unit', 'basis')]
        out += [x.get(k) for x in p.get('posts', []) for k in ('title', 'note')]
    for t in d['trends']:
        out += [t['name'], t.get('kind'), t['summary']] + [x[k] for x in t['stats'] for k in 'kv']
        out += [x.get(k) for x in t['steps'] for k in ('text', 'date')]
    for c in d['captures']:
        if not skip.search(c['keyword'] + ' ' + c['title']):
            out += [c['keyword'], c['title'], c.get('note')] + [v.get('label') for v in c.get('views') or []]
    return [s for s in out if s]


def js_strings(js):
    """스크립트에서 t('…')로 부르는 글과 화면 목록에 적힌 글"""
    js = re.sub(r'/\*.*?\*/', '', js, flags=re.S)
    js = re.sub(r'(?m)(^|\s)//.*$', '', js)
    js = re.sub(r'!/[^\n]*?/\.test', '', js)
    return re.findall(r"(?<![\w])'([^'\n]*[가-힣][^'\n<>$]*)'", js)


class Static(HTMLParser):
    """본문의 글과 안내 속성을 번역으로 바꿔요"""
    def __init__(self, tr):
        super().__init__(convert_charrefs=False)
        self.tr, self.out, self.buf, self.missing, self.keep = tr, [], '', [], 0

    def flush(self):
        raw, self.buf = self.buf, ''
        if HANGUL.search(raw):
            key = re.sub(r'\s+', ' ', html.unescape(raw).replace('\xa0', ' ')).strip()
            if self.keep:                       # 언어 버튼의 '한국어'는 그대로
                pass
            elif key in self.tr:
                lead, tail = re.match(r'\s*', raw)[0], re.search(r'\s*$', raw)[0]
                raw = lead + html.escape(self.tr[key], quote=False) + tail
            else:
                self.missing.append(key)
        self.out.append(raw)

    def handle_starttag(self, tag, attrs):
        self.flush()
        raw = self.get_starttag_text()
        for k, v in attrs:
            if v and HANGUL.search(v):
                if v in self.tr:
                    raw = raw.replace(f'"{v}"', f'"{html.escape(self.tr[v])}"')
                else:
                    self.missing.append(v)
        self.out.append(raw)
        self.keep = tag == 'a' and dict(attrs).get('lang') == 'ko'

    handle_startendtag = handle_starttag
    def handle_endtag(self, tag): self.flush(); self.keep = 0; self.out.append(f'</{tag}>')
    def handle_data(self, d): self.buf += d
    def handle_entityref(self, n): self.buf += f'&{n};'
    def handle_charref(self, n): self.buf += f'&#{n};'
    def handle_comment(self, d): self.flush(); self.out.append(f'<!--{d}-->')


def build(lang, cfg, check):
    tr, src = load(lang), (ROOT / 'index.html').read_text(encoding='utf-8')
    b, j = src.index('<body>'), src.index('<script>')
    head, body, js = src[:b], src[b:j], src[j:]
    st = Static(tr); st.feed(body); st.flush()
    missing = st.missing + [s for s in dict.fromkeys(js_strings(js) + data_strings(cfg))
                            if HANGUL.search(s) and s not in tr and s != '한국어' and not re.search(cfg['page']['season'], s)]
    missing = [m for m in dict.fromkeys(missing) if m not in cfg['page']['skip']]
    if missing:
        print(f'[{lang}] 번역이 없는 글 {len(missing)}개 (한국어로 보여요):')
        print('\n'.join('  ' + m for m in missing))
    if check:
        return not missing

    def sub(pat, rep, s):
        s, n = re.subn(pat, lambda m: m[1] + html.escape(rep) + m[2], s, count=1)
        if n != 1: sys.exit(f'머리글에서 찾지 못했어요: {pat}')
        return s
    head = head.replace('<html lang="ko">', f'<html lang="{lang}">')
    head = sub(r'(<title>).*?(</title>)', cfg['title'], head)
    for k, v in {'name="description"': cfg['description'], 'name="apple-mobile-web-app-title"': cfg['app'],
                 'property="og:url"': f'{SITE}{lang}/', 'property="og:title"': cfg['og_title'],
                 'property="og:description"': cfg['og_description'], 'property="og:image"': f'{SITE}assets/og-{lang}.png'}.items():
        head = sub(rf'(<meta {re.escape(k)} content=").*?(">)', v, head)
    head = re.sub(r'<link rel="manifest"[^>]*>\n', '', head).replace('href="assets/', 'href="../assets/')
    body = ''.join(st.out)
    body = body.replace(' hreflang="ko" aria-current="true"', ' hreflang="ko"').replace('href="./" lang="ko"', 'href="../" lang="ko"')
    body = body.replace(f'href="{lang}/" lang="{lang}" hreflang="{lang}"', f'href="./" lang="{lang}" hreflang="{lang}" aria-current="true"')
    pack = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    out = f'{head}{body}<script>window.PAGE={pack(cfg["page"])};window.I18N={pack(tr)};</script>\n{js}'
    out = out.replace('<!doctype html>\n', '<!doctype html>\n<!-- tools/build_lang.py가 만든 파일이에요. 직접 고치지 말고 index.html이나 i18n/을 고쳐 다시 만들어요 -->\n', 1)
    (ROOT / lang).mkdir(exist_ok=True)
    (ROOT / lang / 'index.html').write_text(out, encoding='utf-8')
    print(f'[{lang}] {lang}/index.html 완료 · 번역 {len(tr)}개')
    return True


if __name__ == '__main__':
    check = '--check' in sys.argv
    ok = [build(l, c, check) for l, c in LANGS.items()]
    sys.exit(0 if all(ok) else 1)
