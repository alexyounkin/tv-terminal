"""Two small HTML pages for pairing: the code on the TV and the approve form on a phone."""
from html import escape

_STYLE = """
body{margin:0;background:#000;color:#e8e8e8;font-family:"DejaVu Sans Mono",ui-monospace,monospace}
main{min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;padding:24px;box-sizing:border-box}
h1{color:#ff9f1c;letter-spacing:2px;font-size:28px;margin:0}
.code{font-size:120px;letter-spacing:24px;color:#fff}
.dim{color:#7b8591;font-size:24px;text-align:center}
form{display:flex;flex-direction:column;gap:12px;width:min(360px,100%)}
input,button{font:inherit;font-size:20px;padding:12px;border-radius:6px;border:1px solid #39414b;background:#0b0e12;color:#fff}
button{background:#ff9f1c;color:#000;border:0;font-weight:700}
.msg{font-size:20px}
"""

PAIR_PAGE = f"""<!doctype html><html><head><meta charset="utf-8"><title>Pair this TV</title>
<meta name="viewport" content="width=device-width"><style>{_STYLE}</style></head>
<body><main><h1>PAIR THIS TV</h1><div class="code" id="code">······</div>
<div class="dim">On your phone, open <b id="url"></b><br>and enter this code.</div>
<div class="dim" id="status"></div></main>
<script>
document.getElementById("url").textContent = location.origin + "/approve";
async function start() {{
  const r = await fetch("api/pair/start", {{ method: "POST" }});
  const {{ code, secret }} = await r.json();
  document.getElementById("code").textContent = code;
  const started = Date.now();
  const timer = setInterval(async () => {{
    if (Date.now() - started > 9.5 * 60 * 1000) {{ clearInterval(timer); return start(); }}
    const p = await fetch(`api/pair/poll?code=${{code}}&secret=${{encodeURIComponent(secret)}}`, {{ cache: "no-store" }});
    if (p.status === 200) {{ clearInterval(timer); location.href = "./"; }}
    else if (p.status === 404) {{ clearInterval(timer); start(); }}
  }}, 2500);
}}
start();
</script></body></html>"""


def approve_page(message: str = "", ok: bool = False) -> str:
    color = "#2ecc71" if ok else "#ff4d4d"
    msg = f'<div class="msg" style="color:{color}">{escape(message)}</div>' if message else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Approve a TV</title>
<meta name="viewport" content="width=device-width"><style>{_STYLE}</style></head>
<body><main><h1>APPROVE A TV</h1>{msg}
<form method="post" action="api/pair/approve">
<input name="code" placeholder="Code on the TV" autocomplete="off" autocapitalize="characters" required>
<input name="device" placeholder="Name (e.g. living room)" maxlength="40" required>
<input name="password" type="password" placeholder="Admin password" required>
<button>Approve</button></form></main></body></html>"""
