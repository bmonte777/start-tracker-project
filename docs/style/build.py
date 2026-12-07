"""Builds docs/style/graphics-directions.html from src/directions.src.html,
inlining the two CAD render crops so the page works as one file.
Usage: python3 docs/style/build.py"""
import base64, pathlib
here = pathlib.Path(__file__).parent
src = (here / "src" / "directions.src.html").read_text(encoding="utf-8")
for key, name in (("__HEAD__", "head.jpg"), ("__CART__", "cartridge.jpg")):
    data = base64.b64encode((here / "src" / "img" / name).read_bytes()).decode()
    src = src.replace(key, "data:image/jpeg;base64," + data)
out = here / "graphics-directions.html"
out.write_text(src, encoding="utf-8")
print(out, len(src), "bytes")
