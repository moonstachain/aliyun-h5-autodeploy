# aliyun-h5-autodeploy

端到端把一份 H5 自动部署到**阿里云 OSS** 并上线为可访问站点。Agent 代做一切，**只在「实名 / 备案 / 付款」处交还人类**。

一个 Claude Code / Agent Skill。给（不想折腾阿里云的）学员/用户做"网页一键上线"。

## 核心主张

> 中国内地建站的真实瓶颈不是技术，是 **ICP 备案**（7–20 天 + 人脸 + 需关联内地服务器，不可外包不可加速）。
> 所以默认走 **香港 region OSS · 免备案** 最高成功率路径，几分钟上线；内地备案、子域名豁免作为可选分支。

## 内置修复的两大隐藏坑

1. **BlockPublicAccess 默认 True**（2024+）→ 不关匿名访问全 403（ACL 显示 public-read 极具迷惑性）。
2. **未备案域名强制下载 HTML** → 内地默认域名对 HTML 返回 `attachment`；香港 region 不受限。

## 快速开始

```bash
pip install -r scripts/requirements.txt
# .env 放 ALIYUN_AK_ID / ALIYUN_AK_SECRET (RAM 子账号最小权限)
python3 scripts/oss_bootstrap.py --bucket myname-h5 --src ./my-h5/
python3 scripts/inject_gate.py --src ./my-h5/index.html --password 123456   # 可选: L1 密码门
python3 scripts/verify_live.py --url <上一步打印的 URL>
```

## 结构

- `SKILL.md` — 协议 / 触发 / 端到端流程 / 人类 checkpoint 最小清单
- `references/runbook.md` — 教学级端到端一步步（可直接讲给学员）
- `references/routing-decision-tree.md` — 三路由（香港/子域名/内地备案）决策树
- `references/landmines.md` — 阿里云坑清单 + 修复代码
- `references/login-gate.md` — L1 自愈式客户端密码门范式
- `scripts/` — `oss_bootstrap.py` / `inject_gate.py` / `verify_live.py`

## 状态

🟡 **v0.1 设计未验级**：基于 H5 部署一手经验 + 阿里云 OSS 两坑实测 + ICP 备案规则核对，
完整阿里云端到端链路待 n=1 真账号 dry-run 后升「已验级」。

## License

MIT
