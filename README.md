# IP 查询

一个和 ip.cd 类似的简单 IP 查询站：打开页面就能看到自己的公网 IPv4、IPv6、地理位置和运营商信息。

## 功能

- ip.cd 风格：顶部导航、渐变标题、IPv4 / IPv6 双卡片（蓝 / 紫配色）、深色模式切换
- IPv4 和 IPv6 分开检测，各自显示地址、位置、ASN / 运营商
- 每种 IP 各自可折叠的详细信息：位置信息（国家、大洲、地区、城市、坐标、时区、欧盟国家）、网络信息（ASN、ISP、数据中心）、连接信息（HTTP 协议、TLS 版本、密码套件、TCP RTT，仅当前连接）
- `GET /api/ip` 返回 JSON，`GET /ip` 返回纯文本 IP，方便 `curl` 使用

## 部署

### Cloudflare Worker（推荐）

```bash
python3 build.py    # 把 index.html 内联进 worker，生成 dist/worker.js
python3 deploy.py   # 通过 Cloudflare API 发布（脚本名 ip-query）
```

发布后地址：`https://ip-query.<你的 workers.dev 子域名>/`

也可以在 Cloudflare 控制台新建 Worker，把 `dist/worker.js` 的内容直接粘贴发布。

Worker 的 `/api/ip` 直接用 Cloudflare 边缘数据（`request.cf`），不需要调外部 API。

### GitHub Pages（可选）

如果把代码推到 GitHub，仓库根目录的 `index.html` 就是完整页面，直接开启 GitHub Pages 即可访问。
Pages 是纯静态托管，没有 `/api/ip`，页面会自动改用 `ipapi.co` 公共 API 作为备用数据源，功能一样。

## 文件

| 文件 | 说明 |
| --- | --- |
| `index.html` | 页面源码（唯一事实来源，也用于 GitHub Pages） |
| `worker.js` | Worker 模板，`__INDEX_HTML__` 由 build.py 替换 |
| `build.py` | 生成 `dist/worker.js` |
| `deploy.py` | 发布到 Cloudflare Worker |
| `wrangler.toml` | Wrangler 配置（main 指向 `dist/worker.js`） |
