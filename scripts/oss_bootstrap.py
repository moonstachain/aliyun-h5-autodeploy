#!/usr/bin/env python3
"""H5 → 阿里云 OSS 一键上线 bootstrap（aliyun-h5-autodeploy 核心脚本）。

做四件事，两大坑已内置修复：
  1. 建桶 (public-read)         —— 已存在则复用 (幂等)
  2. 关 BlockPublicAccess(False) —— ⚠️坑1: 2024+ 默认 True, 不关匿名访问全 403
  3. 开静态网站托管 (index.html)
  4. 递归上传 H5, 按扩展名设正确 Content-Type —— ⚠️坑3: 不设 HTML 会被强制下载

凭证从环境变量 / .env 读 (绝不硬编码):
  ALIYUN_AK_ID, ALIYUN_AK_SECRET
  (可选) ALIYUN_OSS_ENDPOINT 默认 oss-cn-hongkong.aliyuncs.com (香港=免备案, 路由B)

用法:
  python3 oss_bootstrap.py --bucket <name> --src ./h5dir/  [--endpoint oss-cn-hongkong.aliyuncs.com]

⚠️ v0.1 设计未验级: 逻辑依据实测 memory + oss2 文档, 首次真账号运行 = n=1 dry-run。
"""
import argparse, mimetypes, os, pathlib, sys

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".jsx": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".md": "text/markdown; charset=utf-8",
    ".webmanifest": "application/manifest+json",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".ico": "image/x-icon",
}


def _load_dotenv():
    """极简 .env 读取 (无依赖); 已在真实环境变量里则不覆盖。"""
    for d in (pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent.parent):
        f = d / ".env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def content_type_for(name: str) -> str:
    ext = pathlib.Path(name).suffix.lower()
    if ext in CONTENT_TYPES:
        return CONTENT_TYPES[ext]
    guess, _ = mimetypes.guess_type(name)
    return guess or "application/octet-stream"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bucket", required=True, help="OSS bucket 名 (全局唯一)")
    ap.add_argument("--src", required=True, help="H5 目录或单个 .html 文件")
    ap.add_argument("--endpoint", default=os.environ.get(
        "ALIYUN_OSS_ENDPOINT", "oss-cn-hongkong.aliyuncs.com"),
        help="OSS endpoint; 香港 region = 免备案 (路由 B 默认)")
    ap.add_argument("--index", default="index.html", help="静态托管首页")
    ap.add_argument("--prefix", default="", help="上传到桶内的路径前缀")
    args = ap.parse_args()

    _load_dotenv()
    ak_id = os.environ.get("ALIYUN_AK_ID")
    ak_secret = os.environ.get("ALIYUN_AK_SECRET")
    if not ak_id or not ak_secret:
        sys.exit("[oss] 缺 ALIYUN_AK_ID / ALIYUN_AK_SECRET (放 .env 或环境变量; 用 RAM 子账号最小权限)")

    try:
        import oss2
        from oss2.models import BucketWebsite
    except ImportError:
        sys.exit("[oss] 缺 oss2: pip install -r scripts/requirements.txt")

    endpoint = args.endpoint if args.endpoint.startswith("http") else f"https://{args.endpoint}"
    auth = oss2.Auth(ak_id, ak_secret)
    bucket = oss2.Bucket(auth, endpoint, args.bucket)

    # 1. 建桶 (幂等)
    try:
        bucket.create_bucket(oss2.BUCKET_ACL_PUBLIC_READ)
        print(f"[oss] ✅ 建桶 {args.bucket}")
    except oss2.exceptions.ServerError as e:
        if e.code in ("BucketAlreadyExists", "BucketAlreadyOwnedByYou"):
            print(f"[oss] 桶已存在, 复用 {args.bucket}")
        else:
            raise

    # 2. ⚠️坑1: 关 BlockPublicAccess
    try:
        bucket.put_bucket_public_access_block(False)
        print("[oss] ✅ 关闭 BlockPublicAccess (否则匿名访问 403)")
    except Exception as e:
        print(f"[oss] ⚠️ put_bucket_public_access_block 失败: {e} (老 region 可能无此 API, 可忽略)")

    # 3. 静态网站托管
    bucket.put_bucket_website(BucketWebsite(args.index, args.index))
    print(f"[oss] ✅ 静态托管 首页/404 = {args.index}")

    # 4. 上传 (正确 Content-Type)
    src = pathlib.Path(args.src)
    files = []
    if src.is_file():
        files = [(src, src.name)]
    else:
        for p in sorted(src.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                files.append((p, str(p.relative_to(src))))
    n = 0
    for path, rel in files:
        key = (args.prefix.rstrip("/") + "/" + rel).lstrip("/") if args.prefix else rel
        ct = content_type_for(rel)
        bucket.put_object_from_file(key, str(path), headers={"Content-Type": ct})
        n += 1
    print(f"[oss] ✅ 上传 {n} 个文件 (Content-Type 已按扩展名设置)")

    region = args.endpoint.replace("https://", "").replace("http://", "")
    url = f"http://{args.bucket}.{region}/{args.index}"
    print(f"\n[oss] 🌐 访问 URL: {url}")
    print("[oss] 验真: python3 scripts/verify_live.py --url " + url)


if __name__ == "__main__":
    main()
