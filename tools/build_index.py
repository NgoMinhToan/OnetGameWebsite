"""Sinh site/index.html từ tools/index.tpl.html: chèn 2 hàng thú chạy (parade)."""
import os, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
names = sorted(p.stem for p in (root / "site/img/animals").glob("*.webp"))
def row(items):
    one = "".join(f'<span class="tile"><img src="/img/animals/{n}.webp" alt="" loading="lazy" width="54" height="54"></span>' for n in items)
    return one + one  # nhân đôi để chạy vòng liền mạch
half = len(names) // 2
html = (root / "tools/index.tpl.html").read_text()
html = html.replace("{{ROW1}}", row(names[:half])).replace("{{ROW2}}", row(names[half:]))
(root / "site/index.html").write_text(html)
print("site/index.html:", len(names), "con thú")
