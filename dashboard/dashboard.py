#!/usr/bin/env python3
"""Jarvis Control Room - tabbed dashboard with WebGL dot-field over the Supabase brain."""
import os, json, secrets, urllib.request, urllib.error
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse, JSONResponse

def load_env():
    p = Path.home() / ".hermes" / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
load_env()

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_KEY", "")
DASH_USER = os.environ.get("DASHBOARD_USER", "admin")
DASH_PASS = os.environ.get("DASHBOARD_PASSWORD", "")

app = FastAPI(title="Jarvis Control Room")
security = HTTPBasic()

def authd(c: HTTPBasicCredentials = Depends(security)):
    if not (secrets.compare_digest(c.username, DASH_USER) and bool(DASH_PASS)
            and secrets.compare_digest(c.password, DASH_PASS)):
        raise HTTPException(status_code=401, detail="unauthorized",
                            headers={"WWW-Authenticate": "Basic"})
    return True

def sb(table, query=""):
    url = f"{SUPABASE_URL}/rest/v1/{table}{query}"
    r = urllib.request.Request(url, headers={
        "apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"})
    try:
        with urllib.request.urlopen(r, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/data")
def data(_: bool = Depends(authd)):
    return JSONResponse({
        "content_queue": sb("content_queue", "?select=*&order=created_at.desc&limit=50"),
        "posts_log":     sb("posts_log", "?select=*&order=posted_at.desc&limit=50"),
        "research_notes":sb("research_notes", "?select=*&order=created_at.desc&limit=50"),
        "contacts":      sb("contacts", "?select=*&order=created_at.desc&limit=50"),
        "outreach_log":  sb("outreach_log", "?select=*&order=created_at.desc&limit=50"),
    })

@app.get("/", response_class=HTMLResponse)
def home(_: bool = Depends(authd)):
    return HTML

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>JARVIS Control Room</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Inter:wght@400;500;600&display=swap');
:root{--txt:#eaf0ff;--mut:#8190ad;--line:rgba(255,255,255,.09);--panel:rgba(255,255,255,.04);
--cyan:#22d3ee;--violet:#a78bfa;--amber:#fbbf24;--green:#34d399;
--font:'Inter',system-ui,sans-serif;--disp:'Space Grotesk',sans-serif;--mono:'JetBrains Mono',monospace;}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{background:#05070e;color:var(--txt);font-family:var(--font);overflow-x:hidden}
#bg{position:fixed;inset:0;z-index:0;display:block}
.veil{position:fixed;inset:0;z-index:1;pointer-events:none;background:radial-gradient(circle at 50% 32%,transparent 0%,rgba(5,7,14,.55) 60%,rgba(5,7,14,.92) 100%)}
.app{position:relative;z-index:2}
.nav{position:fixed;top:20px;left:50%;transform:translateX(-50%);z-index:30;display:flex;align-items:center;gap:6px;
padding:8px 10px;border-radius:999px;border:1px solid var(--line);background:rgba(18,20,30,.55);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);box-shadow:0 8px 40px rgba(0,0,0,.45)}
.l4{position:relative;width:22px;height:22px;margin:0 8px 0 4px}
.l4 span{position:absolute;width:6px;height:6px;border-radius:50%;background:linear-gradient(135deg,var(--cyan),var(--violet));box-shadow:0 0 8px rgba(34,211,238,.6)}
.l4 .t{top:0;left:50%;transform:translateX(-50%)}.l4 .b{bottom:0;left:50%;transform:translateX(-50%)}
.l4 .le{left:0;top:50%;transform:translateY(-50%)}.l4 .r{right:0;top:50%;transform:translateY(-50%)}
.tab{padding:8px 15px;border-radius:999px;font-size:13px;color:#9aa7c7;cursor:pointer;border:none;background:transparent;transition:.2s;font-family:var(--font)}
.tab:hover{color:#fff}
.tab.active{color:#05070e;background:linear-gradient(135deg,var(--cyan),var(--violet));font-weight:600;box-shadow:0 0 18px rgba(124,160,240,.4)}
.live{display:flex;align-items:center;gap:7px;font-family:var(--mono);font-size:10.5px;color:var(--green);letter-spacing:1px;padding:0 12px 0 8px;border-left:1px solid var(--line);margin-left:4px}
.dot{width:8px;height:8px;border-radius:50%;background:var(--green);box-shadow:0 0 10px var(--green);animation:pp 1.8s infinite}
@keyframes pp{0%,100%{opacity:1}50%{opacity:.3}}
.wrap{max-width:1180px;margin:0 auto;padding:120px 32px 70px}
.hero{text-align:center;margin-bottom:40px}
.hero h1{font-family:var(--disp);font-weight:700;font-size:46px;margin:0;letter-spacing:.5px;background:linear-gradient(90deg,#fff,#a9b8de);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.hero p{color:var(--mut);font-size:16px;margin:10px 0 0}
.view{display:none}.view.active{display:block;animation:fade .45s ease}
@keyframes fade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin-bottom:26px}
.stat{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:20px 22px;overflow:hidden;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);transition:.3s}
.stat:hover{transform:translateY(-5px);border-color:rgba(255,255,255,.22)}
.stat .n{font-family:var(--disp);font-size:42px;font-weight:700;line-height:1;margin:8px 0 5px}
.stat .l{font-family:var(--mono);font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--mut)}
.stat .bar{position:absolute;left:0;top:0;height:3px;width:100%}
.c1 .n{color:var(--cyan)}.c1 .bar{background:var(--cyan);box-shadow:0 0 16px var(--cyan)}
.c2 .n{color:var(--amber)}.c2 .bar{background:var(--amber);box-shadow:0 0 16px var(--amber)}
.c3 .n{color:var(--violet)}.c3 .bar{background:var(--violet);box-shadow:0 0 16px var(--violet)}
.c4 .n{color:var(--green)}.c4 .bar{background:var(--green);box-shadow:0 0 16px var(--green)}
.brief{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:24px 26px;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);font-size:15px;line-height:1.8}
.brief b{color:#fff}.brief .k{color:var(--cyan);font-family:var(--mono)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:22px 24px;backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}
.panel h2{font-family:var(--disp);font-size:13px;letter-spacing:2px;text-transform:uppercase;margin:0 0 14px;display:flex;align-items:center;gap:11px;color:#cdd7f5}
.panel h2::before{content:"";width:6px;height:17px;border-radius:3px;background:linear-gradient(var(--cyan),var(--violet))}
table{width:100%;border-collapse:collapse;font-size:13px}
th{font-family:var(--mono);text-align:left;padding:9px 12px;color:var(--mut);font-size:10px;letter-spacing:1px;text-transform:uppercase;border-bottom:1px solid var(--line)}
td{padding:13px 12px;border-bottom:1px solid rgba(255,255,255,.04);vertical-align:top}
tr:hover td{background:rgba(255,255,255,.022)}
.mono{font-family:var(--mono);color:var(--mut);font-size:12px}
.pill{display:inline-flex;align-items:center;gap:6px;padding:3px 11px;border-radius:999px;font-family:var(--mono);font-size:11px;border:1px solid}
.pill::before{content:"";width:6px;height:6px;border-radius:50%}
.ok{color:var(--green);border-color:rgba(52,211,153,.4);background:rgba(52,211,153,.09)}.ok::before{background:var(--green);box-shadow:0 0 9px var(--green)}
.draft{color:var(--amber);border-color:rgba(251,191,36,.4);background:rgba(251,191,36,.09)}.draft::before{background:var(--amber)}
.idea{color:var(--mut);border-color:var(--line)}.idea::before{background:var(--mut)}
a{color:var(--cyan);text-decoration:none}a:hover{text-shadow:0 0 9px var(--cyan)}
.empty{color:var(--mut);font-family:var(--mono);font-size:12px;padding:18px 12px;text-align:center;opacity:.65}
.trunc{max-width:620px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media(max-width:820px){.stats{grid-template-columns:repeat(2,1fr)}.hero h1{font-size:34px}.wrap{padding:140px 18px 50px}.nav{flex-wrap:wrap;width:calc(100% - 24px);justify-content:center}}
</style></head><body>
<canvas id="bg"></canvas><div class="veil"></div>
<div class="app">
<nav class="nav">
 <div class="l4"><span class="t"></span><span class="b"></span><span class="le"></span><span class="r"></span></div>
 <button class="tab active" data-v="overview">Overview</button>
 <button class="tab" data-v="content">Content</button>
 <button class="tab" data-v="posts">Posts</button>
 <button class="tab" data-v="outreach">Outreach</button>
 <button class="tab" data-v="research">AI Pulse</button>
 <div class="live"><span class="dot"></span><span id="clock"></span></div>
</nav>
<div class="wrap">
 <div class="hero"><h1 id="htitle">Welcome back, Operator</h1><p id="hsub">Your autonomous AI system - live status</p></div>

 <div class="view active" id="v-overview">
  <div class="stats">
   <div class="stat c1"><div class="bar"></div><div class="n" id="s-posts">0</div><div class="l">Posts Published</div></div>
   <div class="stat c2"><div class="bar"></div><div class="n" id="s-queue">0</div><div class="l">Drafts In Queue</div></div>
   <div class="stat c3"><div class="bar"></div><div class="n" id="s-research">0</div><div class="l">Research Notes</div></div>
   <div class="stat c4"><div class="bar"></div><div class="n" id="s-contacts">0</div><div class="l">Contacts</div></div>
  </div>
  <div class="brief" id="brief">Loading briefing...</div>
 </div>

 <div class="view" id="v-content"><div class="panel"><h2>Content Queue</h2><div id="t-content"></div></div></div>
 <div class="view" id="v-posts"><div class="panel"><h2>Published Posts</h2><div id="t-posts"></div></div></div>
 <div class="view" id="v-outreach">
  <div class="panel" style="margin-bottom:20px"><h2>Contacts</h2><div id="t-contacts"></div></div>
  <div class="panel"><h2>Outreach Log</h2><div id="t-outreach"></div></div>
 </div>
 <div class="view" id="v-research"><div class="panel"><h2>AI Pulse &mdash; Intel Feed</h2><div id="t-research"></div></div></div>
</div></div>
<script>
function esc(s){return (s==null?'':String(s)).replace(/[&<>]/g,function(c){return({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]);});}
function dt(s){return esc((s||'').slice(0,16).replace('T',' '));}
function countUp(el,to){to=to||0;var f=parseInt(el.textContent)||0;if(f===to){el.textContent=to;return;}var t0=performance.now(),d=700;function s(t){var p=Math.min(1,(t-t0)/d);el.textContent=Math.round(f+(to-f)*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(s);}requestAnimationFrame(s);}
function pill(s){var k=(s==='success'||s==='posted')?'ok':(s==='drafted'?'draft':'idea');return '<span class="pill '+k+'">'+esc(s||'-')+'</span>';}
function table(rows,cols){
 if(!rows||rows.error||!rows.length)return '<div class="empty">'+(rows&&rows.error?esc(rows.error):'no entries yet')+'</div>';
 var h='<table><tr>'+cols.map(function(c){return '<th>'+c.h+'</th>';}).join('')+'</tr>';
 rows.forEach(function(r){h+='<tr>'+cols.map(function(c){return '<td>'+c.f(r)+'</td>';}).join('')+'</tr>';});
 return h+'</table>';}
function tabs(){
 var bs=document.querySelectorAll('.tab');
 bs.forEach(function(b){b.onclick=function(){
  bs.forEach(function(x){x.classList.remove('active');});b.classList.add('active');
  document.querySelectorAll('.view').forEach(function(v){v.classList.remove('active');});
  document.getElementById('v-'+b.dataset.v).classList.add('active');
 };});
}
function num(a){return (a&&a.length)||0;}
function load(){
 fetch('/api/data').then(function(r){return r.json();}).then(function(d){
  var posts=num(d.posts_log), queue=(d.content_queue&&d.content_queue.filter(function(x){return x.status!=='posted';}).length)||0;
  var research=num(d.research_notes), contacts=num(d.contacts);
  countUp(document.getElementById('s-posts'),posts);
  countUp(document.getElementById('s-queue'),queue);
  countUp(document.getElementById('s-research'),research);
  countUp(document.getElementById('s-contacts'),contacts);
  var latest=(d.posts_log&&d.posts_log[0])||null;
  var nextq=(d.content_queue&&d.content_queue.filter(function(x){return x.status!=='posted';})[0])||null;
  var b='Your system is <b>online</b> and running autonomously. ';
  b+='So far it has published <span class="k">'+posts+'</span> post'+(posts===1?'':'s')+', ';
  b+='has <span class="k">'+queue+'</span> draft'+(queue===1?'':'s')+' awaiting your approval, ';
  b+='logged <span class="k">'+research+'</span> research note'+(research===1?'':'s')+' and <span class="k">'+contacts+'</span> contact'+(contacts===1?'':'s')+'.';
  if(latest){b+='<br><br><b>Latest post:</b> '+esc(latest.platform||'')+' - '+pill(latest.status)+(latest.post_url?' <a href="'+esc(latest.post_url)+'" target="_blank">view &#8599;</a>':'')+' <span class="mono">('+dt(latest.posted_at)+')</span>';}
  if(nextq){b+='<br><b>Next in queue:</b> '+esc((nextq.topic||'').slice(0,90))+' '+pill(nextq.status);}
  document.getElementById('brief').innerHTML=b;
  document.getElementById('t-posts').innerHTML=table(d.posts_log,[
   {h:'When',f:function(r){return '<span class="mono">'+dt(r.posted_at)+'</span>';}},
   {h:'Platform',f:function(r){return esc(r.platform);}},
   {h:'Status',f:function(r){return pill(r.status);}},
   {h:'Link',f:function(r){return r.post_url?'<a href="'+esc(r.post_url)+'" target="_blank">view &#8599;</a>':'';}}]);
  document.getElementById('t-content').innerHTML=table(d.content_queue,[
   {h:'When',f:function(r){return '<span class="mono">'+dt(r.created_at)+'</span>';}},
   {h:'Topic',f:function(r){return '<div class="trunc">'+esc(r.topic)+'</div>';}},
   {h:'Platform',f:function(r){return esc(r.platform);}},
   {h:'Status',f:function(r){return pill(r.status);}}]);
  document.getElementById('t-contacts').innerHTML=table(d.contacts,[
   {h:'Name',f:function(r){return esc(r.name);}},
   {h:'Org',f:function(r){return esc(r.org);}},
   {h:'Email',f:function(r){return esc(r.email);}},
   {h:'Stage',f:function(r){return pill(r.stage);}}]);
  document.getElementById('t-outreach').innerHTML=table(d.outreach_log,[
   {h:'When',f:function(r){return '<span class="mono">'+dt(r.created_at)+'</span>';}},
   {h:'Channel',f:function(r){return esc(r.channel);}},
   {h:'Message',f:function(r){return '<div class="trunc">'+esc(r.message)+'</div>';}},
   {h:'Follow-up',f:function(r){return '<span class="mono">'+esc(r.next_followup||'')+'</span>';}}]);
  document.getElementById('t-research').innerHTML=table(d.research_notes,[
   {h:'When',f:function(r){return '<span class="mono">'+dt(r.created_at)+'</span>';}},
   {h:'Headline',f:function(r){return '<div class="trunc">'+esc(r.topic)+'</div>';}},
   {h:'Why it matters',f:function(r){return '<div class="trunc">'+esc(r.summary)+'</div>';}},
   {h:'Source',f:function(r){return r.source_url?'<a href="'+esc(r.source_url)+'" target="_blank">link &#8599;</a>':'';}}]);
 }).catch(function(e){});
}
function clock(){var n=new Date();document.getElementById('clock').textContent=n.toLocaleTimeString('en-US',{hour12:false});}
function initBG(){
 var c=document.getElementById('bg');var gl=c.getContext('webgl2');
 if(!gl){c.style.background='#05070e';return;}
 function rs(){c.width=innerWidth*Math.min(devicePixelRatio,2);c.height=innerHeight*Math.min(devicePixelRatio,2);c.style.width=innerWidth+'px';c.style.height=innerHeight+'px';gl.viewport(0,0,c.width,c.height);}
 rs();addEventListener('resize',rs);
 var vs='#version 300 es\nin vec2 pos;out vec2 fc;uniform vec2 u_res;void main(){gl_Position=vec4(pos,0.,1.);vec2 uv=(pos+1.)*0.5;fc=uv*u_res;fc.y=u_res.y-fc.y;}';
 var fs='#version 300 es\nprecision highp float;in vec2 fc;out vec4 o;uniform float u_t;uniform vec2 u_res;'
  +'float PHI=1.61803398874989484820459;float rnd(vec2 xy){return fract(tan(distance(xy*PHI,xy)*0.5)*xy.x);}'
  +'void main(){float total=26.0,d=2.6;vec2 st=fc;float op=step(0.0,st.x)*step(0.0,st.y);'
  +'vec2 st2=vec2(floor(st.x/total),floor(st.y/total));float show=rnd(st2);'
  +'float r=rnd(st2*floor((u_t/5.0)+show+5.0));float opp[10]=float[10](0.04,0.05,0.07,0.09,0.12,0.16,0.22,0.3,0.42,0.62);'
  +'op*=opp[int(clamp(r,0.0,0.99)*10.0)];'
  +'op*=1.0-step(d/total,fract(st.x/total));op*=1.0-step(d/total,fract(st.y/total));'
  +'vec3 col=mix(vec3(0.32,0.84,0.97),vec3(0.66,0.55,0.98),show);o=vec4(col*op,1.0);}';
 function sh(t,s){var x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);return x;}
 var p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,vs));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);gl.useProgram(p);
 var buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
 var loc=gl.getAttribLocation(p,'pos');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
 var uT=gl.getUniformLocation(p,'u_t'),uR=gl.getUniformLocation(p,'u_res');var t0=performance.now();
 function draw(){gl.uniform1f(uT,(performance.now()-t0)/1000);gl.uniform2f(uR,c.width,c.height);gl.clearColor(0.02,0.027,0.055,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);requestAnimationFrame(draw);}
 draw();
}
initBG();tabs();clock();setInterval(clock,1000);load();setInterval(load,30000);
</script></body></html>"""
