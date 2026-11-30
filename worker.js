// Cloudflare Worker：IP 查询站（与 ip.cd 类似的简单版）
//
// 部署方式：
//   1. python3 build.py        # 把 index.html 内联进 worker，生成 dist/worker.js
//   2. python3 deploy.py       # 通过 Cloudflare API 发布为 Worker（脚本名 ip-query）
//   也可以在 Cloudflare 控制台新建 Worker，把 dist/worker.js 的内容直接粘贴发布。
//
// 路由：
//   GET /          -> 返回查询页面（index.html）
//   GET /api/ip    -> 返回 JSON：IP、国家、城市、ASN 等（取自 Cloudflare 边缘数据）
//   GET /ip        -> 返回纯文本 IP（方便 curl）

// __INDEX_HTML__ 由 build.py 替换为 index.html 的内容（JSON 字符串）。
const INDEX_HTML = "__INDEX_HTML__";

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const cf = request.cf || {};
    const ip = request.headers.get("CF-Connecting-IP") || "";

    // 主地址数据只算一次：/api/ip 返回它，/ 也把它直出进 HTML（SSR），首屏不用等接口
    const data = {
      ip: ip,
      country: cf.country || "",
      countryCode: cf.country || "",
      city: cf.city || "",
      region: cf.region || "",
      latitude: cf.latitude != null ? String(cf.latitude) : "",
      longitude: cf.longitude != null ? String(cf.longitude) : "",
      timezone: cf.timezone || "",
      asn: cf.asn ? "AS" + cf.asn : "",
      asOrganization: cf.asOrganization || "",
      colo: cf.colo || "",
      family: ip.indexOf(":") !== -1 ? "IPv6" : "IPv4",
      httpProtocol: cf.httpProtocol || "",
      tlsVersion: cf.tlsVersion || "",
      tlsCipher: cf.tlsCipher || "",
      clientTcpRtt: cf.clientTcpRtt != null ? String(cf.clientTcpRtt) : "",
    };

    if (url.pathname === "/api/ip") {
      return new Response(JSON.stringify(data), {
        headers: {
          "content-type": "application/json; charset=utf-8",
          "cache-control": "no-store",
          "access-control-allow-origin": "*",
        },
      });
    }

    if (url.pathname === "/ip") {
      return new Response(ip + "\n", {
        headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" },
      });
    }

    const ssr = '<script id="ssr-data" type="application/json">' + JSON.stringify(data) + '</' + 'script>';
    return new Response(INDEX_HTML.replace("<!--SSR-->", ssr), {
      headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" },
    });
  },
};
