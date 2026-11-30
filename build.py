#!/usr/bin/env python3
"""把 index.html 内联进 worker.js，生成可直接发布的 dist/worker.js。"""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))

html = open(os.path.join(BASE, "index.html"), encoding="utf-8").read()
tpl = open(os.path.join(BASE, "worker.js"), encoding="utf-8").read()
assert '"__INDEX_HTML__"' in tpl, "worker.js 里找不到占位符"
built = tpl.replace('"__INDEX_HTML__"', json.dumps(html))

os.makedirs(os.path.join(BASE, "dist"), exist_ok=True)
out = os.path.join(BASE, "dist", "worker.js")
open(out, "w", encoding="utf-8").write(built)
print(f"built {out} ({len(built)} bytes)")
