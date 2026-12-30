"""Sinh website đa ngôn ngữ vào dist/.

- Chép site/ (ảnh, font, css, icon, app-ads.txt) sang dist/.
- Với mỗi ngôn ngữ trong LANGS: dist/<code>/index.html, policy.html, 404.html
  từ src/index.html, src/page.html và chuỗi trong src/strings/<code>.json.
- Chính sách: bản tiếng Việt (src/policy/vi.html) là bản chính, viết tay;
  ngôn ngữ khác sinh từ các khoá p_* trong file chuỗi.
- Sinh dist/lang-map.conf: map nginx chọn ngôn ngữ theo cookie `lang`
  rồi theo Accept-Language (không khớp thì tiếng Anh).

Chạy: python3 tools/build.py   (Dockerfile cũng chạy lệnh này)
"""
import html
import os
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, SITE, DIST = ROOT / "src", ROOT / "site", ROOT / "dist"
BASE = "https://onetgame.minhtoan.dev"
PLAY_URL = "https://play.google.com/store/apps/details?id=dev.minhtoan.onetgame"
CSS_V = "4"

# code (trong URL), tên bản địa, html lang, hướng chữ, og:locale, nhóm chữ
LANGS = [
    ("af", "Afrikaans", "af", "ltr", "af_ZA", "latin"),
    ("am", "አማርኛ", "am", "ltr", "am_ET", "other"),
    ("ar", "العربية", "ar", "rtl", "ar_AR", "other"),
    ("az", "Azərbaycan", "az", "ltr", "az_AZ", "latin"),
    ("be", "Беларуская", "be", "ltr", "be_BY", "other"),
    ("bg", "Български", "bg", "ltr", "bg_BG", "other"),
    ("bn", "বাংলা", "bn", "ltr", "bn_BD", "other"),
    ("ca", "Català", "ca", "ltr", "ca_ES", "latin"),
    ("cs", "Čeština", "cs", "ltr", "cs_CZ", "latin"),
    ("da", "Dansk", "da", "ltr", "da_DK", "latin"),
    ("de", "Deutsch", "de", "ltr", "de_DE", "latin"),
    ("el", "Ελληνικά", "el", "ltr", "el_GR", "other"),
    ("en", "English", "en", "ltr", "en_US", "latin"),
    ("es", "Español", "es", "ltr", "es_ES", "latin"),
    ("et", "Eesti", "et", "ltr", "et_EE", "latin"),
    ("eu", "Euskara", "eu", "ltr", "eu_ES", "latin"),
    ("fa", "فارسی", "fa", "rtl", "fa_IR", "other"),
    ("fi", "Suomi", "fi", "ltr", "fi_FI", "latin"),
    ("fil", "Filipino", "fil", "ltr", "tl_PH", "latin"),
    ("fr", "Français", "fr", "ltr", "fr_FR", "latin"),
    ("gl", "Galego", "gl", "ltr", "gl_ES", "latin"),
    ("gu", "ગુજરાતી", "gu", "ltr", "gu_IN", "other"),
    ("he", "עברית", "he", "rtl", "he_IL", "other"),
    ("hi", "हिन्दी", "hi", "ltr", "hi_IN", "other"),
    ("hr", "Hrvatski", "hr", "ltr", "hr_HR", "latin"),
    ("hu", "Magyar", "hu", "ltr", "hu_HU", "latin"),
    ("hy", "Հայերեն", "hy", "ltr", "hy_AM", "other"),
    ("id", "Bahasa Indonesia", "id", "ltr", "id_ID", "latin"),
    ("is", "Íslenska", "is", "ltr", "is_IS", "latin"),
    ("it", "Italiano", "it", "ltr", "it_IT", "latin"),
    ("ja", "日本語", "ja", "ltr", "ja_JP", "other"),
    ("ka", "ქართული", "ka", "ltr", "ka_GE", "other"),
    ("kk", "Қазақ тілі", "kk", "ltr", "kk_KZ", "other"),
    ("km", "ខ្មែរ", "km", "ltr", "km_KH", "other"),
    ("kn", "ಕನ್ನಡ", "kn", "ltr", "kn_IN", "other"),
    ("ko", "한국어", "ko", "ltr", "ko_KR", "other"),
    ("ky", "Кыргызча", "ky", "ltr", "ky_KG", "other"),
    ("lo", "ລາວ", "lo", "ltr", "lo_LA", "other"),
    ("lt", "Lietuvių", "lt", "ltr", "lt_LT", "latin"),
    ("lv", "Latviešu", "lv", "ltr", "lv_LV", "latin"),
    ("mk", "Македонски", "mk", "ltr", "mk_MK", "other"),
    ("ml", "മലയാളം", "ml", "ltr", "ml_IN", "other"),
    ("mn", "Монгол", "mn", "ltr", "mn_MN", "other"),
    ("mr", "मराठी", "mr", "ltr", "mr_IN", "other"),
    ("ms", "Bahasa Melayu", "ms", "ltr", "ms_MY", "latin"),
    ("my", "မြန်မာ", "my", "ltr", "my_MM", "other"),
    ("ne", "नेपाली", "ne", "ltr", "ne_NP", "other"),
    ("nl", "Nederlands", "nl", "ltr", "nl_NL", "latin"),
    ("no", "Norsk", "no", "ltr", "nb_NO", "latin"),
    ("pa", "ਪੰਜਾਬੀ", "pa", "ltr", "pa_IN", "other"),
    ("pl", "Polski", "pl", "ltr", "pl_PL", "latin"),
    ("pt", "Português", "pt", "ltr", "pt_BR", "latin"),
    ("ro", "Română", "ro", "ltr", "ro_RO", "latin"),
    ("ru", "Русский", "ru", "ltr", "ru_RU", "other"),
    ("si", "සිංහල", "si", "ltr", "si_LK", "other"),
    ("sk", "Slovenčina", "sk", "ltr", "sk_SK", "latin"),
    ("sl", "Slovenščina", "sl", "ltr", "sl_SI", "latin"),
    ("sq", "Shqip", "sq", "ltr", "sq_AL", "latin"),
    ("sr", "Српски", "sr", "ltr", "sr_RS", "other"),
    ("sv", "Svenska", "sv", "ltr", "sv_SE", "latin"),
    ("sw", "Kiswahili", "sw", "ltr", "sw_KE", "latin"),
    ("ta", "தமிழ்", "ta", "ltr", "ta_IN", "other"),
    ("te", "తెలుగు", "te", "ltr", "te_IN", "other"),
    ("th", "ไทย", "th", "ltr", "th_TH", "other"),
    ("tr", "Türkçe", "tr", "ltr", "tr_TR", "latin"),
    ("uk", "Українська", "uk", "ltr", "uk_UA", "other"),
    ("ur", "اردو", "ur", "rtl", "ur_PK", "other"),
    ("uz", "Oʻzbek", "uz", "ltr", "uz_UZ", "latin"),
    ("vi", "Tiếng Việt", "vi", "ltr", "vi_VN", "latin"),
    ("zh-hans", "简体中文", "zh-Hans", "ltr", "zh_CN", "other"),
    ("zh-hant", "繁體中文", "zh-Hant", "ltr", "zh_TW", "other"),
    ("zu", "isiZulu", "zu", "ltr", "zu_ZA", "latin"),
]
CODES = [l[0] for l in LANGS]

# Accept-Language -> code: thẻ đầu tiên; regex nginx xét theo thứ tự.
ACCEPT_ALIASES = [
    (r"~*^zh-(tw|hk|mo|hant)", "zh-hant"),
    (r"~*^zh", "zh-hans"),
    (r"~*^(nb|nn|no)\b", "no"),
    (r"~*^(he|iw)\b", "he"),
    (r"~*^(id|in)\b", "id"),
    (r"~*^(fil|tl)\b", "fil"),
]


def load(code):
    p = SRC / "strings" / f"{code}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def fill(tpl, values):
    out = tpl
    for k, v in values.items():
        out = out.replace("{{" + k + "}}", v)
    if "{{" in out:
        left = sorted({s.split("}}")[0] for s in out.split("{{")[1:]})
        raise SystemExit(f"Chưa điền: {left}")
    return out


def switcher(cur, page, label):
    items = []
    for code, name, hl, *_ in LANGS:
        href = f"/{code}/" + ("policy" if page == "policy" else "")
        cur_attr = ' aria-current="true"' if code == cur else ""
        items.append(f'<li><a href="{href}" lang="{hl}" hreflang="{hl}" data-lang="{code}"{cur_attr}>{html.escape(name)}</a></li>')
    name = dict((l[0], l[1]) for l in LANGS)[cur]
    return (
        '<details class="lang-sw"><summary aria-label="' + html.escape(label) + '">'
        '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/>'
        '<path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
        f'<span>{html.escape(name)}</span></summary><ul>' + "".join(items) + "</ul></details>"
    )


LANG_SCRIPT = (
    "<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-lang]');"
    "if(a){document.cookie='lang='+a.dataset.lang+';path=/;max-age=31536000;samesite=lax';}});"
    "document.addEventListener('keydown',function(e){if(e.key==='Escape'){var d=document.querySelector('.lang-sw[open]');if(d)d.removeAttribute('open');}});"
    "document.addEventListener('click',function(e){var d=document.querySelector('.lang-sw[open]');if(d&&!d.contains(e.target))d.removeAttribute('open');});</script>"
)


def hreflang(page):
    suffix = "policy" if page == "policy" else ""
    links = [f'<link rel="alternate" hreflang="{hl}" href="{BASE}/{c}/{suffix}">' for c, _, hl, *_ in LANGS]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}/{suffix}">')
    return "\n".join(links)


def footer(t, lang):
    return (
        '<footer>\n  <div class="wrap">\n'
        f'    <a href="/{lang}/policy">{t["footer_policy"]}</a>\n'
        f'    <a href="mailto:mtoan2610@gmail.com">{t["footer_contact"]}</a>\n'
        '    <span class="copy">© 2026 Minh Toàn · minhtoan.dev</span>\n  </div>\n</footer>'
    )


def parade_rows():
    names = sorted(p.stem for p in (SITE / "img/animals").glob("*.webp"))
    def row(items):
        one = "".join(f'<span class="tile"><img src="/img/animals/{n}.webp" alt="" loading="lazy" width="54" height="54"></span>' for n in items)
        return one + one
    half = len(names) // 2
    return row(names[:half]), row(names[half:])


def policy_body(t):
    """Chính sách cho ngôn ngữ khác tiếng Việt, từ các khoá p_*."""
    g = lambda k: t[k]
    rows = "".join(f"<tr><td>{g(f'p_r{i}a')}</td><td>{g(f'p_r{i}b')}</td></tr>" for i in range(1, 6))
    return f"""<main class="panel doc">
    <h1>{g('p_title')}</h1>
    <p class="meta">{g('p_app')}: <strong>Nối Thú</strong> (Android, <code>dev.minhtoan.onetgame</code>)<br>{g('p_dev')}: Minh Toàn · {g('p_contact')}: <a href="mailto:mtoan2610@gmail.com">mtoan2610@gmail.com</a><br>{g('p_eff')}: {g('p_date')}</p>
    <p class="note">{g('p_prevail')} <a href="/vi/policy" lang="vi">Tiếng Việt</a></p>
    <div class="toc"><strong>{g('p_sum')}</strong><ul><li>{g('p_sum1')}</li><li>{g('p_sum2')}</li><li>{g('p_sum3')}</li></ul></div>
    <h2>1. {g('p_h1')}</h2><p>{g('p_1')}</p>
    <h2>2. {g('p_h2')}</h2><p>{g('p_2a')}</p><p>{g('p_2b')}</p>
    <h2>3. {g('p_h3')}</h2><p>{g('p_3a')}</p><p>{g('p_3b')}</p>
    <table><tr><th>{g('p_th1')}</th><th>{g('p_th2')}</th></tr>{rows}</table>
    <p>{g('p_3c')} <a href="https://policies.google.com/privacy" rel="noopener">Google Privacy Policy</a> · <a href="https://policies.google.com/technologies/partner-sites" rel="noopener">{g('p_partner')}</a></p>
    <h3>{g('p_h3b')}</h3><ul><li>{g('p_c1')}</li><li>{g('p_c2')}</li><li>{g('p_c3')}</li></ul>
    <h2>4. {g('p_h4')}</h2><p>{g('p_4')}</p>
    <h2>5. {g('p_h5')}</h2><p>{g('p_5')}</p>
    <h2>6. {g('p_h6')}</h2><p>{g('p_6')}</p>
    <h2>7. {g('p_h7')}</h2><p>{g('p_7')} <a href="https://myadcenter.google.com/" rel="noopener">My Ad Center</a></p>
    <h2>8. {g('p_h8')}</h2><p>{g('p_8')}</p>
    <h2>9. {g('p_h9')}</h2><p>Email: <a href="mailto:mtoan2610@gmail.com">mtoan2610@gmail.com</a><br>Website: <a href="{BASE}">onetgame.minhtoan.dev</a></p>
  </main>"""


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SITE, DIST)
    en = load("en")
    index_tpl = (SRC / "index.html").read_text(encoding="utf-8")
    page_tpl = (SRC / "page.html").read_text(encoding="utf-8")
    vi_policy = (SRC / "policy" / "vi.html").read_text(encoding="utf-8")
    row1, row2 = parade_rows()
    missing_report = {}
    for code, name, hl, d, ogl, script in LANGS:
        t = load(code)
        if t is None:
            if not os.environ.get("PARTIAL"):
                raise SystemExit(f"Thiếu src/strings/{code}.json")
            t = {}
        missing = [k for k in en if k not in t and not (code == "vi" and k.startswith("p_"))]
        if missing:
            missing_report[code] = missing
        t = {**en, **t}
        common = {
            "lang": code, "html_lang": hl, "dir": d, "script": script, "v": CSS_V,
            "switcher": "", "footer": footer(t, code), "lang_script": LANG_SCRIPT,
            "nav_aria": t["nav_aria"],
        }
        # Trang chủ
        vals = {**{k: v for k, v in t.items() if not k.startswith("p_")}, **common,
                "switcher": switcher(code, "index", t["lang_label"]),
                "hreflang": hreflang("index"), "og_locale": ogl, "ROW1": row1, "ROW2": row2,
                "play_url": PLAY_URL}
        out = DIST / code
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(fill(index_tpl, vals), encoding="utf-8")
        # Chính sách
        body = ("<main class=\"panel doc\">\n" + vi_policy + "\n  </main>") if code == "vi" else policy_body(t)
        head = hreflang("policy") + f'\n<link rel="canonical" href="{BASE}/{code}/policy">'
        pol = {**common, "switcher": switcher(code, "policy", t["lang_label"]), "head_extra": head,
               "page_title": t["p_title"] if code != "vi" else "Chính sách bảo mật",
               "page_desc": html.escape(t["p_title"] + " – Nối Thú (dev.minhtoan.onetgame)"),
               "home": t["home"], "body": body}
        if code == "vi":
            pol["page_title"] = "Chính sách bảo mật"
        (out / "policy.html").write_text(fill(page_tpl, pol), encoding="utf-8")
        # 404
        nf_body = (
            '<div class="center" style="padding:70px 0 90px"><div class="panel" style="max-width:460px;margin:0 auto;padding:30px 28px 34px">'
            '<span class="tile" style="display:inline-block;width:96px;height:96px;padding:14px 14px 22px"><img src="/img/animals/06_fox.webp" alt=""></span>'
            f'<h1 style="margin:10px 0 4px">{t["nf_title"]}</h1><p style="margin:0 0 22px">{t["nf_p"]}</p>'
            f'<a class="btn" href="/{code}/">{t["home"]}</a></div></div>'
        )
        nf = {**common, "switcher": switcher(code, "index", t["lang_label"]), "head_extra": '<meta name="robots" content="noindex">',
              "page_title": t["nf_title"], "page_desc": t["nf_title"], "home": t["home"], "body": nf_body}
        (out / "404.html").write_text(fill(page_tpl, nf), encoding="utf-8")

    # Map nginx
    lines = ["# Sinh bởi tools/build.py", "map $http_accept_language $lang_accept {", "    default en;"]
    lines += [f'    "{rx}" {code};' for rx, code in ACCEPT_ALIASES]
    for c in CODES:
        if c.startswith("zh") or c in ("no", "he", "id", "fil"):
            continue
        lines.append(f'    "~*^{c}\\b" {c};')
    lines += ["}", "map $cookie_lang $lang {", "    default $lang_accept;"]
    lines += [f"    {c} {c};" for c in CODES]
    lines.append("}")
    (ROOT / "dist-conf").mkdir(exist_ok=True)
    (ROOT / "dist-conf" / "lang-map.conf").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if missing_report:
        for c, ks in missing_report.items():
            print(f"[cảnh báo] {c}: thiếu {len(ks)} khoá, dùng tiếng Anh: {', '.join(ks[:6])}…", file=sys.stderr)
    print(f"dist/: {len(LANGS)} ngôn ngữ")


if __name__ == "__main__":
    main()
