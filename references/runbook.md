# 端到端 Runbook · H5 → 阿里云上线（教学级，可直接讲给学员）

> 主路径 = **路由 B：香港 region OSS · 免备案**。这是学员"真能上线"成功率最高的路。
> 标注：🤖 = agent 代做 · 🙋 = 人类必做（实名/付款/授权）

---

## 阶段 0 · 预检（🤖）

确认：
- H5 是什么形态？单 `index.html` / 多文件前端（含 `*.js *.css 子目录`）/ zip / 一个线上 URL。
- 入口文件名（默认 `index.html`）。
- 是否需要"登录"？默认走 **L1 客户端密码门**（见 login-gate.md）。

> 多文件前端（如 React/Babel-standalone 应用）：保持目录结构整体上传，入口设 `index.html`。

---

## 阶段 1 · 阿里云账号 + 凭证

1. 🙋 **用户注册阿里云账号**（aliyun.com）。
2. 🙋 **实名认证**（个人/企业，需刷脸或上传证件，**一次性**，约几分钟~1 天）。
   - 没实名 → 不能买任何资源。这是第一个硬 gate，但只做一次。
3. 🤖 用户授权后，agent 在 RAM 控制台建**最小权限子账号**：
   - 新建 RAM 用户 → 授权策略 `AliyunOSSFullAccess`（或自定义只含目标桶）。
   - 生成 AccessKey ID / Secret → 存入本地 `.env`（**绝不进 git**）。
   - ⚠️ 永远不用主账号 AccessKey。

```
# .env （本地，gitignore）
ALIYUN_AK_ID=LTAI5t...
ALIYUN_AK_SECRET=...
ALIYUN_OSS_ENDPOINT=oss-cn-hongkong.aliyuncs.com   # 香港 region = 免备案
ALIYUN_OSS_BUCKET=<学员英文名>-h5
```

---

## 阶段 2 · 路由判断（🤖）

- 学员**已有已备案主域名**？→ 路由 C（子域名豁免），可直接用内地 region + 子域名。
- 否则默认 → **路由 B（香港 region）**，免备案，最快。
- 明确要求内地极速大流量、且能等 7–20 天？→ 路由 A（见 routing-decision-tree.md 的备案流程）。

---

## 阶段 3 · OSS Bootstrap（🤖 一条命令）

```bash
pip install -r scripts/requirements.txt          # 首次
python3 scripts/oss_bootstrap.py \
  --bucket "$ALIYUN_OSS_BUCKET" \
  --endpoint "$ALIYUN_OSS_ENDPOINT" \
  --src ./student-h5/                              # H5 目录或单文件
```

脚本内部按顺序做（**坑都已内置修复**）：
1. 建桶（`BUCKET_ACL_PUBLIC_READ`）。
2. ⚠️ **关 BlockPublicAccess**：`put_bucket_public_access_block(False)` —— 不做这步匿名访问全 403。
3. 开**静态网站托管**：首页 `index.html`。
4. 递归上传 H5，**按扩展名设正确 Content-Type**（`.html→text/html; charset=utf-8`，`.js→application/javascript`，`.css→text/css` …）—— 不设 HTML 会被强制下载。

完成后脚本打印外网访问 URL（静态托管 endpoint，形如
`http://<bucket>.oss-cn-hongkong.aliyuncs.com/index.html`）。

---

## 阶段 4 · 登录层（🤖）

默认 **L1 客户端密码门**（纯前端、零后端、最高成功率）：

```bash
python3 scripts/inject_gate.py --src ./student-h5/index.html --password 123456
```

把自愈式密码门注入 `<head>` 顶（详见 login-gate.md），再重新上传。
需要真用户账号体系（注册/登录/数据）= L2，需另接阿里云函数计算 FC / 轻量服务器，超出本 skill 默认范围。

---

## 阶段 5 ·（可选）自定义域名 + HTTPS（🤖 + 🙋）

OSS 默认 endpoint 可直接用（香港 region 渲染正常），但若要好看的网址 + HTTPS：

1. 🤖 给候选域名 → 🙋 **用户在阿里云买域名 + 域名实名**（刷脸，~1–3 天出证）。
2. 🤖 在 OSS 桶「域名管理」绑定自定义域名 → 阿里云自动配 CNAME（或在域名解析里加 CNAME 指向桶外网 endpoint）。
3. 🤖 申请**免费 DV SSL 证书**（阿里云数字证书管理，免费款）→ 绑定到自定义域名 → 开 HTTPS。

> 香港 region + 自定义域名 = **无需备案**即可渲染 HTML + HTTPS。这是免备案路线的完整形态。

---

## 阶段 6 · 验真（🤖）

```bash
python3 scripts/verify_live.py --url <访问URL>
```

通过标准：
- `HTTP/1.1 200`
- `Content-Type: text/html; charset=utf-8`（**不是** `application/octet-stream` / 带 `Content-Disposition: attachment`）
- 浏览器打开能**渲染**而非下载。

---

## 阶段 7 · 交付（🤖）

给用户一张交付卡：
- 访问 URL（+ 自定义域名 if any）
- 登录密码（L1）
- 一键重部署命令（改了 H5 后重跑 `oss_bootstrap.py` 即覆盖上线）
- 月度成本预估（OSS 存储 + 流量，小站点通常 < ¥5/月）

---

## 各阶段人类只做的（汇总）

| 阶段 | 人类动作 | 频次 |
|---|---|---|
| 1 | 阿里云实名（刷脸） | 一次 |
| 1 | 授权 agent 用 RAM 子账号 | 一次 |
| 5 | 域名付款 + 域名实名 | 仅要自定义域名 |
| 各处 | 付款确认 | 按需，金额很小 |
| A 路 | ICP 备案刷脸 + 等审核 | 仅内地路由 |

走默认 B + 默认 endpoint：**用户只需 实名 + 授权 + （几乎免费）付款**，其余 agent 全包。
