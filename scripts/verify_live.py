#!/usr/bin/env python3
"""验真: H5 是否真上线且能渲染 (aliyun-h5-autodeploy)。

通过标准:
  - HTTP 200
  - Content-Type 含 text/html
  - 无 Content-Disposition: attachment  (否则浏览器下载而非渲染 = 坑2 未解)

用法: python3 verify_live.py --url http://<bucket>.oss-cn-hongkong.aliyuncs.com/index.html
"""
import argparse, sys, urllib.request


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    args = ap.parse_args()

    req = urllib.request.Request(args.url, method="GET",
                                 headers={"User-Agent": "Mozilla/5.0 (aha-verify)"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
    except Exception as e:
        sys.exit(f"[verify] ❌ 请求失败: {e}")

    code = r.status
    ct = r.headers.get("Content-Type", "")
    cd = r.headers.get("Content-Disposition", "")
    body_head = r.read(400).decode("utf-8", "replace")

    ok_code = code == 200
    ok_html = "text/html" in ct.lower()
    ok_render = "attachment" not in cd.lower()

    print(f"[verify] HTTP {code}")
    print(f"[verify] Content-Type: {ct or '(空)'}")
    print(f"[verify] Content-Disposition: {cd or '(无, 好)'}")
    print(f"[verify] body 开头: {body_head[:80].strip()!r}")
    print(f"[verify] 200={ok_code}  text/html={ok_html}  可渲染(非attachment)={ok_render}")

    if ok_code and ok_html and ok_render:
        print("[verify] ✅ 上线验真通过: 浏览器能直接渲染")
        return
    print("[verify] ❌ 未通过 —— 对照 references/landmines.md:")
    if not ok_code:
        print("  · 非 200: 多半是坑1 BlockPublicAccess 未关 (403) 或路径/桶名错")
    if not ok_render or not ok_html:
        print("  · 被下载/类型不对: 坑2 (内地未备案域名) 或坑3 (上传 Content-Type 缺失)")
    sys.exit(1)


if __name__ == "__main__":
    main()
