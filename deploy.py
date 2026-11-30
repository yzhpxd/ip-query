#!/usr/bin/env python3
"""发布 IP 查询站到 Cloudflare Worker（脚本名 ip-query）。

先跑 build.py 生成 dist/worker.js，再用 Cloudflare 连接器 CLI 调 API 发布。
用法：python3 deploy.py
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ACCOUNT_ID = "679e402d18eff163fb7e4750b9996241"
SCRIPT = "ip-query"
CLI = "/opt/hatch/bin/cloudflare"

# 1. 构建
r = subprocess.run([sys.executable, os.path.join(BASE, "build.py")],
                   capture_output=True, text=True)
print(r.stdout, end="")
if r.returncode != 0:
    print(r.stderr, file=sys.stderr)
    sys.exit(1)

built = open(os.path.join(BASE, "dist", "worker.js"), encoding="utf-8").read()
metadata = {"main_module": "worker.js", "compatibility_date": "2025-01-01"}

code = (
    "async () => { const fd = new FormData(); "
    "fd.append('metadata', new Blob(["
    + json.dumps(json.dumps(metadata))
    + "], {type: 'application/json'})); "
    "fd.append('worker.js', new Blob(["
    + json.dumps(built)
    + "], {type: 'application/javascript+module'}), 'worker.js'); "
    "const r = await cloudflare.request({method: 'PUT', "
    f"path: '/accounts/{ACCOUNT_ID}/workers/scripts/{SCRIPT}', "
    "body: fd}); return JSON.stringify(r).slice(0, 3000); }"
)

r = subprocess.run([CLI, "execute", "--arguments-json", json.dumps({"code": code})],
                   capture_output=True, text=True, timeout=600)
print("DEPLOY RESULT:", r.stdout[:3000])
if r.stderr:
    print(r.stderr[:2000], file=sys.stderr)
if r.returncode != 0:
    sys.exit(1)

# 2. 开启 workers.dev 访问。新脚本通过 API 创建时 workers.dev 默认是关闭的，
# 不开会 404 + error code: 1042。端点：POST /workers/scripts/{SCRIPT}/subdomain
code2 = (
    "async () => { const r = await cloudflare.request({method: 'POST', "
    f"path: '/accounts/{ACCOUNT_ID}/workers/scripts/{SCRIPT}/subdomain', "
    "body: {enabled: true}}); return JSON.stringify(r).slice(0, 1000); }"
)
r = subprocess.run([CLI, "execute", "--arguments-json", json.dumps({"code": code2})],
                   capture_output=True, text=True, timeout=120)
print("SUBDOMAIN RESULT:", r.stdout[:1000])
if r.returncode != 0:
    sys.exit(1)
print(" live at: https://ip-query.cn0514.workers.dev/")
