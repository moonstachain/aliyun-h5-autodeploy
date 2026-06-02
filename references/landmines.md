# 阿里云 OSS 部署坑清单 + 修复（实测沉淀）

## 坑 1 · BlockPublicAccess 默认 True（2024+）★必修

新建 bucket 即使设了 `public-read` ACL，匿名访问仍 **403**——因为阿里云 2024 起给新桶默认开 `BlockPublicAccess`（凌驾于 ACL 的全局拦截器）。

**极具迷惑性**：bucket ACL 显示 `public-read` ✅、object ACL `default` ✅、静态托管"已开启" ✅，**就是 403**。不知道这个 flag 会去查 ACL/endpoint/region/SDK 版本，全查不出。

**修复**（建桶后立即）：
```python
bucket.create_bucket(oss2.BUCKET_ACL_PUBLIC_READ)
bucket.put_bucket_public_access_block(False)   # ← 关键
```
**诊断**：
```python
print(bucket.get_bucket_public_access_block().block_public_access)  # True 就是这个坑
```
**安全副作用**：关掉 = 该桶对象真的公网可读。**只对意图公开的 H5 桶关**，任何含敏感数据的桶保持 True。

## 坑 2 · 未备案域名强制下载 HTML ★必修

阿里云 OSS **内地默认域名**（`*.oss-cn-*.aliyuncs.com`）对 HTML 强制返回
`Content-Disposition: attachment` → 浏览器**下载而非渲染**。这是"未备案域名禁止建站"的合规策略，**不是 bug**。

**两种解**：
- **香港 region**（路由 B）：不受此限，默认 endpoint 即可渲染。← 默认走这
- **内地**：必须绑**已备案的自定义域名**才渲染。

⚠️ 坑 1 和坑 2 是**两层独立问题**，别混淆：坑 1 决定"能不能访问(403)"，坑 2 决定"访问到了是下载还是渲染"。

## 坑 3 · Content-Type 缺失 → 也会变下载

上传时若不显式设 Content-Type，OSS 给 HTML 默认 `application/octet-stream` → 下载。
**修复**：上传按扩展名映射：
```
.html → text/html; charset=utf-8
.js   → application/javascript; charset=utf-8
.css  → text/css; charset=utf-8
.json → application/json; charset=utf-8
.svg  → image/svg+xml
.md   → text/markdown; charset=utf-8
```

## 坑 4 · 多文件前端的相对路径

多文件应用（React/Babel-standalone、含 `data/ components/ styles/`）上传时**保持目录结构**，相对引用才有效。静态托管首页设 `index.html`，404 页可设 `index.html`（SPA fallback）。

## 坑 5 · HTTPS

OSS 默认 endpoint 自带 HTTPS。自定义域名要 HTTPS 必须**单独申请并绑定 SSL 证书**（阿里云数字证书管理有免费 DV 款），否则只有 HTTP。

## 坑 6 · 凭证安全

- 用 **RAM 子账号最小权限**，不用主账号 AccessKey。
- AK 从 `.env`/环境变量读，`.env` 进 `.gitignore`，grep 确认不进 git（`LTAI5t` 前缀是阿里云 AK 特征）。
- 每个学员凭证隔离。

## 坑 7 · 跨境访问速度（路由 B 的代价）

香港 region 内地访问比内地节点慢一档。需内地极速 → 叠加 CDN（DCDN/全站加速，注意加速域名也可能触发备案要求），或走路由 A/C。给学员说清这个 tradeoff。
