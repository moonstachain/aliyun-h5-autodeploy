# L1 客户端自愈密码门（轻量"登录"）

> 复用自 h5.odysseyinst.com（CEO / INVEST / qishi 子页）实战范式。
> 纯前端、零后端、最高成功率 —— 适合"给学员的 H5 加个访问口令"这类需求。

## 为什么自愈

很多 H5（尤其 bundler 导出的单文件包）启动时会 `document.documentElement.replaceWith(...)` 整树替换，注入在 body/head 的静态 overlay 会被蒸发。**自愈式** = `setInterval` 周期性检查门是否还在，不在就重挂；window 与 timer 跨整树替换存活。

## 注入点 = `<head>` 顶

抢在 `unpkg` 等 parser-blocking 脚本下载前先遮屏。放 body 后会被 CDN 下载拖几秒才显。

## 范式（注入片段）

```html
<script>
(function(){
  var KEY = 'h5_gate_<bucket>_v1';           // 每站独立 localStorage 命名空间
  var HASH = '<sha256(密码)>';                // 明文密码不入页面，只存 sha256
  async function sha(s){
    var b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
    return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
  }
  function unlocked(){ try{ return localStorage.getItem(KEY)===HASH; }catch(e){ return false; } }
  var node=null, timer=setInterval(ensure,150);
  document.addEventListener('DOMContentLoaded',ensure);
  window.addEventListener('load',ensure);
  function ensure(){
    if(unlocked()){ if(node){node.remove();node=null;} clearInterval(timer); document.documentElement.style.overflow=''; return; }
    if(!node || !node.isConnected || node.ownerDocument!==document){
      node = build(); (document.body||document.documentElement).appendChild(node);
      document.documentElement.style.overflow='hidden';
    }
  }
  function build(){
    var d=document.createElement('div');
    d.style.cssText='position:fixed;inset:0;z-index:2147483647;background:#0d2018;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:16px;font-family:system-ui';
    d.innerHTML='<div style="color:#d4b86a;letter-spacing:.2em">请输入访问口令</div>'+
      '<input id="_gp" type="password" style="padding:10px 14px;background:#14301f;border:1px solid #b08d57;color:#f0e6d2;outline:none"/>'+
      '<button id="_gb" style="padding:8px 22px;background:#b08d57;border:0;color:#0d2018;cursor:pointer">进 入</button>'+
      '<div id="_ge" style="color:#c89a8e;font-size:12px;height:14px"></div>';
    var go=async function(){
      var v=d.querySelector('#_gp').value;
      if(await sha(v)===HASH){ try{localStorage.setItem(KEY,HASH);}catch(e){} ensure(); }
      else d.querySelector('#_ge').textContent='口令错误';
    };
    d.querySelector('#_gb').onclick=go;
    d.querySelector('#_gp').addEventListener('keydown',function(e){ if(e.key==='Enter') go(); });
    return d;
  }
})();
</script>
```

`scripts/inject_gate.py` 把上述片段（用真实 sha256 + KEY 替换占位）插到第一个 `<head>` 之后。改密码 = 重新注入。

## 验证

- 首次访问 → 遮屏要口令；输错 → "口令错误"；输对 → 门消失 + localStorage 记住 + 刷新不再弹。
- bundler replaceWith 页：等 ≥2s 让整树替换跑完，门应仍在（自愈生效）。

## L2 展望（真账号体系）

需注册/登录/用户数据时，静态托管不够，须接后端：
- **阿里云函数计算 FC**（serverless，便宜）+ 表格存储/RDS，或
- **阿里云轻量应用服务器**跑一个小后端。

L2 跳出本 skill 默认范围，作为单独分期（scope 翻倍：要后端鉴权 + 数据库 + 可能触发备案）。
