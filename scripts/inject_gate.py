#!/usr/bin/env python3
"""给 H5 入口注入 L1 自愈式客户端密码门 (aliyun-h5-autodeploy)。

明文密码不入页面: 只写入 sha256。注入点 = 第一个 <head> 之后 (抢在阻塞脚本前遮屏)。
幂等: 已含 MARKER 则跳过。

用法:
  python3 inject_gate.py --src ./h5/index.html --password 123456 [--key h5_gate_mybucket_v1]
"""
import argparse, hashlib, pathlib, re, sys

MARKER = "AHA_L1_GATE_V1"   # aliyun-h5-autodeploy L1 gate marker

SNIPPET = """
<!-- {marker} · L1 自愈密码门 (aliyun-h5-autodeploy) -->
<script>
(function(){{
  var KEY='{key}', HASH='{hash}';
  async function sha(s){{var b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s));return [].slice.call(new Uint8Array(b)).map(function(x){{return x.toString(16).padStart(2,'0');}}).join('');}}
  function unlocked(){{try{{return localStorage.getItem(KEY)===HASH;}}catch(e){{return false;}}}}
  var node=null,timer=setInterval(ensure,150);
  document.addEventListener('DOMContentLoaded',ensure);window.addEventListener('load',ensure);
  function ensure(){{
    if(unlocked()){{if(node){{node.remove();node=null;}}clearInterval(timer);document.documentElement.style.overflow='';return;}}
    if(!node||!node.isConnected||node.ownerDocument!==document){{node=build();(document.body||document.documentElement).appendChild(node);document.documentElement.style.overflow='hidden';}}
  }}
  function build(){{
    var d=document.createElement('div');
    d.style.cssText='position:fixed;inset:0;z-index:2147483647;background:#0d2018;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:16px;font-family:system-ui,sans-serif';
    d.innerHTML='<div style="color:#d4b86a;letter-spacing:.2em;font-size:15px">请输入访问口令</div>'+
      '<input id="_gp" type="password" autocomplete="off" style="padding:10px 14px;background:#14301f;border:1px solid #b08d57;color:#f0e6d2;outline:none;border-radius:2px"/>'+
      '<button id="_gb" style="padding:8px 24px;background:#b08d57;border:0;color:#0d2018;cursor:pointer;letter-spacing:.2em;border-radius:2px">进 入</button>'+
      '<div id="_ge" style="color:#c89a8e;font-size:12px;height:14px"></div>';
    var go=async function(){{var v=d.querySelector('#_gp').value;if(await sha(v)===HASH){{try{{localStorage.setItem(KEY,HASH);}}catch(e){{}}ensure();}}else{{d.querySelector('#_ge').textContent='口令错误';}}}};
    d.querySelector('#_gb').onclick=go;
    d.querySelector('#_gp').addEventListener('keydown',function(e){{if(e.key==='Enter')go();}});
    setTimeout(function(){{d.querySelector('#_gp').focus();}},50);
    return d;
  }}
}})();
</script>
<!-- /{marker} -->
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="H5 入口 .html")
    ap.add_argument("--password", required=True, help="访问口令 (只存 sha256, 不入页面明文)")
    ap.add_argument("--key", default=None, help="localStorage 命名空间 (默认按文件名生成)")
    args = ap.parse_args()

    p = pathlib.Path(args.src)
    if not p.is_file():
        sys.exit(f"[gate] 入口不存在: {p}")
    html = p.read_text(encoding="utf-8", errors="replace")
    if MARKER in html:
        print("[gate] 已注入过, 跳过 (幂等)")
        return

    key = args.key or f"h5_gate_{p.stem}_v1"
    h = hashlib.sha256(args.password.encode("utf-8")).hexdigest()
    snippet = SNIPPET.format(marker=MARKER, key=key, hash=h)

    m = re.search(r"<head[^>]*>", html, re.I)
    if m:
        out = html[:m.end()] + snippet + html[m.end():]
    else:
        mb = re.search(r"<body[^>]*>", html, re.I)
        if not mb:
            sys.exit("[gate] 未找到 <head> / <body>")
        out = html[:mb.end()] + snippet + html[mb.end():]
    p.write_text(out, encoding="utf-8")
    print(f"[gate] ✅ 注入 L1 密码门到 {p}  (KEY={key}, sha256={h[:12]}...)")
    print("[gate] 明文口令未写入页面; 重新上传该文件即生效。改密码 = 改源后重注入。")


if __name__ == "__main__":
    main()
