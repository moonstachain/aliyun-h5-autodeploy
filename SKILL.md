---
name: aliyun-h5-autodeploy
description: >-
  端到端把一份 H5（静态网页 / 多文件前端应用 / dashboard）自动部署到阿里云对象存储 OSS 并上线为可访问的 HTTPS 站点，
  agent 全程代做，只在「账号实名 / 域名实名 / ICP 备案人脸 / 付款」这几处把控制权交还人类。
  默认走「香港 region OSS · 免备案」最高成功率路径，几分钟内上线；内地备案、子域名豁免作为可选分支。
  内置阿里云两大隐藏坑的修复（BlockPublicAccess 默认拦截、未备案域名强制下载 HTML），并复用「自愈式客户端密码门」做轻量登录。
  触发词：把 H5 部署到阿里云 / 帮学员上线网页 / 阿里云 OSS 静态托管 / 自动部署到阿里云 / H5 上线 / 域名+备案+部署一条龙 /
  aliyun deploy / 把这个网页发布上线 / 给用户一键上线。
  不要用于：非阿里云云厂商（腾讯云 COS / AWS S3 / Cloudflare 各有不同策略）、需要复杂后端账号体系的应用（那是 L2，需另接后端）。
license: MIT
---

# aliyun-h5-autodeploy · H5 → 阿里云 端到端自动上线

把一份 H5 自动部署到阿里云 OSS 并上线，**agent 代做一切，只在合规与付款处交还人类**。

## 何时用

用户/学员有一份做好的 H5（单 HTML、多文件前端、dashboard、绿皮书式 React app 等），想让它**真正上线、有个能打开的网址**，但不想自己折腾阿里云。本 skill 让 agent 端到端跑完，用户只需刷脸实名 + 付款。

## 核心认知（务必先读，这是成败手）

> **中国内地建站的真实瓶颈不是技术，是 ICP 备案。**
> 阿里云 OSS 默认域名会把 HTML **强制下载而非渲染**，要正常打开必须绑**已备案的自定义域名**；
> 而内地 ICP 备案 = 实名 + 人脸核验 + 需关联一台内地服务器 + 管局审核 **7–20 个工作日**，
> 这是**不可外包、不可加速**的人工 gate。

**所以本 skill 默认走「香港 region OSS · 免备案」**：自定义域名（甚至默认 endpoint）直接渲染 HTML，几分钟上线，把多日人工 gate 从主路径彻底移除。这就是「对用户友好」的可兑现版本。

## 三路由（先判断走哪条）

| 路由 | 条件 | 上线速度 | 人类 gate |
|---|---|---|---|
| **B 香港 OSS（默认推荐）** | 求快 / 面向全球港澳台 / 可接受内地访问略慢 | 几分钟–当天 | 账号实名 + 付款 |
| **C 子域名豁免** | 学员**已有已备案主域名** | 当天 | 无新增备案 |
| **A 内地 OSS + ICP 备案** | 必须内地极速 / 大流量 | 7–20 天 | 实名 + 人脸 + 备案审核 |

决策树与详细取舍见 [references/routing-decision-tree.md](references/routing-decision-tree.md)。**默认 B**。

## 端到端流程（agent 执行顺序）

标注：🤖 agent 全做 · 🙋 人类 checkpoint · ⚠️ 坑（见 landmines）

1. **预检** 🤖 — 确认 H5 来源（目录 / zip / URL）、入口文件、是否多文件应用。
2. **账号** 🙋 用户注册阿里云 + **实名认证（刷脸，一次性）** → 🤖 用户授权后建**最小权限 RAM 子账号**拿 AccessKey（仅 `oss` 权限，**绝不用主账号 key，每个学员隔离**）。
3. **路由判断** 🤖 — 按上表选 B/C/A。默认 B。
4. **（B/C）跳过备案** / **（A）** 🙋 引导 ICP 备案（见 routing 文档）。
5. **OSS bootstrap** 🤖 — `scripts/oss_bootstrap.py`：建桶 → ⚠️**关 BlockPublicAccess** → 开静态托管 → 上传（⚠️**显式 Content-Type**）。
6. **登录层** 🤖 — 默认 L1：`scripts/inject_gate.py` 注入自愈式客户端密码门（见 [references/login-gate.md](references/login-gate.md)）。
7. **（可选）自定义域名 + HTTPS** 🤖 配 CNAME + 免费 DV 证书；🙋 域名付款 + 域名实名。
8. **验真** 🤖 — `scripts/verify_live.py`：`curl` 必须看到 `HTTP 200` + `Content-Type: text/html`（**不是 attachment**）。
9. **交付** 🤖 — 给用户：访问 URL + 密码 + 一键重部署命令。

详细教学级 runbook（可直接讲给学员）：[references/runbook.md](references/runbook.md)。

## 人类 checkpoint 最小清单（用户真正只需做这几下）

1. 阿里云账号**实名认证**（刷脸，一次性）
2. **付款**确认（OSS 几乎免费；域名可选，约 ¥30–60/年）
3. **域名实名**（仅当要自定义域名时，刷脸）
4. **ICP 备案人脸**（仅内地路由 A）

> 走默认 B + OSS 默认 endpoint，用户极端情况下只需 **1+2** 两步即可上线。

## 两大必修坑（详见 [references/landmines.md](references/landmines.md)）

1. **BlockPublicAccess 默认 True**（2024+）：建桶后**必须** `bucket.put_bucket_public_access_block(False)`，否则匿名访问全 403，且 ACL 显示 public-read 极具迷惑性。
2. **未备案域名强制下载 HTML**：内地默认域名对 HTML 返回 `Content-Disposition: attachment`（浏览器下载不渲染）。香港 region 不受此限；内地必须绑已备案自定义域名。上传时务必显式 `Content-Type: text/html; charset=utf-8`。

## 凭证与安全（治理线）

- AccessKey 走 **RAM 子账号最小权限**，从环境变量/`.env` 读，**绝不硬编码、绝不进 git**。
- 每个学员的桶/域名/凭证**隔离**，agent 操作的是学员自己授权的子账号。
- 公开桶 = 对象真的公网可读，**只对意图公开的 H5 桶关 BlockPublicAccess**；任何含敏感数据的桶保持 True。

## 验真等级（诚实声明）

🟡 **v0.1 设计未验级**：基于 H5 部署一手经验 + 阿里云 OSS 两坑实测 memory + ICP 备案规则 web 核对，但**完整阿里云端到端链路尚未真跑**。首次真实部署 = n=1 dry-run，跑通后把真实时延/截图回填本 skill 升「已验级」。

## References

- [references/runbook.md](references/runbook.md)：教学级端到端一步步（Route B 主 + A/C fallback）
- [references/routing-decision-tree.md](references/routing-decision-tree.md)：三路由决策树 + 备案现实
- [references/landmines.md](references/landmines.md)：阿里云坑清单 + 修复代码
- [references/login-gate.md](references/login-gate.md)：L1 自愈式密码门范式（复用） + L2 展望

## Scripts

- `scripts/oss_bootstrap.py`：建桶 + 关 BlockPublicAccess + 静态托管 + 上传（正确 Content-Type）
- `scripts/inject_gate.py`：给 H5 注入 L1 自愈密码门
- `scripts/verify_live.py`：curl 验真 200 + text/html
- `scripts/requirements.txt`：`oss2`（首次 `pip install -r` ）
