"""
Generate a self-contained dark-themed HTML rating app for the Boa-vs-Dola-Seed
comparison. Reads the v0.2 scoring workbook (criteria + question text) and the
generated answer files, embeds them as JSON, and references the local videos by
relative path. Writes:

    scoring-app.html   (at the mg-vau repo root, next to questions/)

Per question: a "Score" view (two answers side by side, rendered from markdown +
the criteria table with True/False toggles per system, auto-tallied) and a "Video"
view (plays the task's .mp4(s)). Two reviewers, progress, JSON/CSV export (CSV is
grouped by question with a column per model and per-question + grand totals). Open
by double-clicking; videos load because the page and questions/ folder are siblings.
"""

import json
from pathlib import Path
import openpyxl

ROOT = Path(__file__).parent.parent
XLSX = ROOT / "evaluation" / "Benchmark evaluation sheet v0.2 (Boa vs Dola-Seed).xlsx"
QDIR = ROOT / "questions"
OUT = ROOT / "scoring-app.html"


def read_answer(folder, fname):
    p = QDIR / folder / fname
    return p.read_text() if p.exists() else "(answer file not found)"


def collect():
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    tasks = []
    for ws in wb.worksheets:
        if ws.title == "Summary":
            continue
        question = ws.cell(1, 1).value or ""
        ref = ws.cell(1, 3).value or ""
        folder = ref.split("·")[0].strip() if "·" in ref else ref.strip()
        videos = ref.split("·")[1].strip() if "·" in ref else ""
        criteria = []
        r = 3
        while ws.cell(r, 1).value:
            criteria.append({"c": ws.cell(r, 1).value, "q": ws.cell(r, 2).value or ""})
            r += 1
        # actual .mp4 files in the folder -> relative src from repo root
        vids = []
        d = QDIR / folder
        if d.exists():
            for mp4 in sorted(d.glob("*.mp4")):
                vids.append({"name": mp4.stem, "src": f"questions/{folder}/{mp4.name}"})
        tasks.append({
            "id": ws.title,
            "title": question,
            "folder": folder,
            "videos": videos,
            "videoFiles": vids,
            "criteria": criteria,
            "answers": {
                "Boa": read_answer(folder, "boa-labels-claude.txt"),
                "Dola-Seed": read_answer(folder, "dolaseed-labels-claude.txt"),
            },
        })
    return tasks


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MG-VAU v0.2 — Scoring</title>
<style>
  :root{
    --bg:#0e1019;--bg2:#141826;--panel:#1a1f30;--panel2:#222842;--border:#2a3150;
    --text:#e7eaf3;--muted:#9aa1bd;--faint:#6d7596;
    --accent:#5b8def;--accent2:#3f6fd6;--purple:#8b7bf0;
    --a:#4aa3df;--b:#e0699a;--good:#2fa37a;--good-bg:#13311f;--bad:#c0506e;--bad-bg:#3a1622;
  }
  *{margin:0;padding:0;box-sizing:border-box}
  body{font-family:'DM Sans',system-ui,-apple-system,sans-serif;background:var(--bg);color:var(--text);line-height:1.55}
  header{position:sticky;top:0;z-index:20;background:var(--bg2);border-bottom:1px solid var(--border);
    padding:.6rem 1rem;display:flex;gap:.8rem;align-items:center;flex-wrap:wrap}
  .badge{background:#2a2050;color:#b9a8ff;font-size:.7rem;font-weight:700;padding:.15rem .5rem;border-radius:6px;letter-spacing:.03em}
  header h1{font-size:.95rem;font-weight:600;color:var(--text)}
  .spacer{flex:1}
  select,button{font:inherit;border:1px solid var(--border);background:var(--panel);color:var(--text);border-radius:8px;padding:.35rem .6rem;cursor:pointer}
  button:hover{border-color:var(--accent)}
  button.primary{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
  button.primary:hover{background:var(--accent2)}
  label.inline{display:flex;align-items:center;gap:.4rem;font-size:.82rem;color:var(--muted)}
  .progress{font-size:.82rem;color:var(--muted)}
  /* question tabs */
  .tabs{display:flex;flex-wrap:wrap;gap:.3rem;padding:.6rem 1rem;background:var(--bg2);border-bottom:1px solid var(--border)}
  .tab{font-size:.78rem;padding:.32rem .6rem;border:1px solid var(--border);border-radius:8px;background:var(--panel);color:var(--muted);cursor:pointer;display:flex;gap:.35rem;align-items:center}
  .tab:hover{color:var(--text)}
  .tab.active{color:#fff;border-color:var(--accent);box-shadow:0 0 0 1px var(--accent) inset;background:var(--panel2)}
  .tab .dot{font-size:.7rem;color:var(--faint)}.tab .dot.done{color:var(--good)}
  main{padding:1.1rem 1.3rem 4rem;max-width:1320px;margin:0 auto}
  .qhead{display:flex;align-items:flex-start;gap:1rem;margin-bottom:.8rem}
  .qhead h2{font-size:1.2rem;font-weight:700}
  .qhead .ref{color:var(--muted);font-size:.82rem;margin-top:.15rem}
  .subtabs{display:flex;gap:.4rem;margin:.4rem 0 1rem}
  .subtab{padding:.4rem .9rem;border:1px solid var(--border);border-radius:8px;background:var(--panel);color:var(--muted);cursor:pointer;font-size:.85rem}
  .subtab.active{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
  .answers{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-bottom:1.4rem}
  .ans{border:1px solid var(--border);border-radius:12px;background:var(--panel);overflow:hidden;display:flex;flex-direction:column}
  .ans .h{padding:.55rem .9rem;font-weight:700;color:#fff;font-size:.9rem;letter-spacing:.02em;flex:none}
  .ans.A .h{background:var(--a)}.ans.B .h{background:var(--b)}
  .ans .md{padding:1rem 1.15rem;max-height:72vh;overflow:auto;font-size:.9rem;line-height:1.65;color:#d7dcec}
  .ans .md::-webkit-scrollbar{width:10px}
  .ans .md::-webkit-scrollbar-thumb{background:var(--panel2);border-radius:6px;border:2px solid var(--panel)}
  .ans .md::-webkit-scrollbar-thumb:hover{background:var(--border)}
  .ans .md h1{font-size:1.1rem;color:#fff;font-weight:700;line-height:1.35;margin:0 0 .7rem;padding-bottom:.45rem;border-bottom:1px solid var(--border)}
  .ans .md h2{font-size:.98rem;color:#fff;font-weight:700;line-height:1.35;margin:1.25rem 0 .45rem;padding-left:.6rem;border-left:3px solid var(--accent)}
  .ans .md h3{font-size:.9rem;color:var(--text);font-weight:700;margin:.9rem 0 .35rem}
  .ans .md h4,.ans .md h5,.ans .md h6{font-size:.85rem;color:var(--muted);font-weight:700;margin:.75rem 0 .3rem}
  .ans .md h1:first-child,.ans .md h2:first-child,.ans .md h3:first-child{margin-top:0}
  .ans .md p{margin:.55rem 0}
  .ans .md ul,.ans .md ol{margin:.55rem 0 .55rem 1.25rem}
  .ans .md li{margin:.28rem 0}
  .ans .md hr{border:0;border-top:1px solid var(--border);margin:1.1rem 0}
  .ans .md strong{color:#fff;font-weight:700}
  .ans .md code{background:var(--panel2);padding:.05rem .3rem;border-radius:4px;font-family:ui-monospace,Menlo,monospace;font-size:.92em}
  .ans .md .ts{display:inline-block;font-family:ui-monospace,Menlo,monospace;font-size:.78em;font-weight:600;color:#bcd0ff;background:rgba(91,141,239,.16);border:1px solid rgba(91,141,239,.32);padding:0 .35rem;border-radius:5px;margin:0 .12rem;vertical-align:baseline;white-space:nowrap}
  table{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--border);border-radius:10px;overflow:hidden}
  th,td{padding:.6rem .75rem;border-bottom:1px solid var(--border);vertical-align:top;text-align:left;font-size:.85rem}
  thead th{background:var(--panel2);color:var(--text);font-weight:600}
  th.sc,td.sc{text-align:center;width:150px}
  td.crit b{color:var(--text);font-size:.92rem} td.crit .ek{color:var(--muted);font-size:.82rem;margin-top:.3rem;line-height:1.45}
  tbody tr:nth-child(even):not(.totrow) td{background:rgba(255,255,255,.018)}
  tbody tr:not(.totrow):hover td{background:rgba(91,141,239,.07)}
  tbody tr:last-child td{border-bottom:0}
  .seg{display:inline-flex;border:1px solid var(--border);border-radius:8px;overflow:hidden}
  .seg button{border:0;border-radius:0;padding:.28rem .7rem;background:var(--panel2);color:var(--muted);min-width:58px;font-weight:600}
  .seg button.on1{background:var(--good);color:#fff;font-weight:700}
  .seg button.on0{background:var(--bad);color:#fff;font-weight:700}
  .totrow td{font-weight:700;color:var(--text);background:var(--bg2)}
  video{width:100%;border-radius:10px;background:#000;border:1px solid var(--border)}
  .vid-wrap{margin-bottom:1rem}.vid-wrap .lbl{font-size:.8rem;color:var(--muted);margin-bottom:.3rem}
  .vid-fallback{font-size:.8rem;color:var(--faint);margin-top:.3rem}
  .navbtns{display:flex;gap:.5rem;margin-top:1.2rem}
  .results table{max-width:560px}
  a{color:var(--accent)}
</style>
</head>
<body>
<header>
  <span class="badge">Eval</span>
  <h1>MG-VAU v0.2 · Boa vs Dola-Seed</h1>
  <label class="inline">Reviewer
    <select id="reviewer"><option>Reviewer 1</option><option>Reviewer 2</option></select>
  </label>
  <span class="spacer"></span>
  <span class="progress" id="progress"></span>
  <button id="resultsBtn">Results</button>
  <button id="exportJson">JSON</button>
  <button id="exportCsv" class="primary">Export CSV</button>
</header>
<div class="tabs" id="tabs"></div>
<main id="main"></main>
<script>
const DATA = __DATA__;
const SYSTEMS=["Boa","Dola-Seed"];
const LS="mgvau_v2_scores";
let reviewer="Reviewer 1", idx=0, sub="score", showResults=false;
let scores=JSON.parse(localStorage.getItem(LS)||"{}");
function rev(){scores[reviewer]=scores[reviewer]||{};return scores[reviewer];}
function ts(t){const r=rev();r[t.id]=r[t.id]||{};SYSTEMS.forEach(s=>{r[t.id][s]=r[t.id][s]||t.criteria.map(()=>null);});return r[t.id];}
function save(){localStorage.setItem(LS,JSON.stringify(scores));}
function complete(t){const x=ts(t);return SYSTEMS.every(s=>x[s].every(v=>v===0||v===1));}
function esc(s){return(s==null?"":String(s)).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}
function md(src){
  const inline=s=>esc(s)
    .replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>')
    .replace(/(^|[^*])\*([^*]+)\*/g,'$1<em>$2</em>')
    .replace(/`([^`]+)`/g,'<code>$1</code>')
    .replace(/\((\d{1,2}:\d{2}(?:\s*[–—-]\s*\d{1,2}:\d{2})?)\)/g,'<span class="ts">$1</span>');
  const lines=(src==null?"":String(src)).split(/\r?\n/);
  let html="",list=null;
  const closeList=()=>{if(list){html+="</"+list+">";list=null;}};
  for(const raw of lines){
    const line=raw.replace(/\s+$/,"");let m;
    if(/^\s*(-{3,}|\*{3,}|_{3,})\s*$/.test(line)){closeList();html+="<hr>";continue;}
    if(m=line.match(/^(#{1,6})\s+(.*)$/)){closeList();html+="<h"+m[1].length+">"+inline(m[2])+"</h"+m[1].length+">";continue;}
    if(m=line.match(/^\s*[-*+]\s+(.*)$/)){if(list!=="ul"){closeList();list="ul";html+="<ul>";}html+="<li>"+inline(m[1])+"</li>";continue;}
    if(m=line.match(/^\s*\d+\.\s+(.*)$/)){if(list!=="ol"){closeList();list="ol";html+="<ol>";}html+="<li>"+inline(m[1])+"</li>";continue;}
    if(line.trim()===""){closeList();continue;}
    closeList();html+="<p>"+inline(line)+"</p>";
  }
  closeList();return html;
}

function renderTabs(){
  const el=document.getElementById('tabs');el.innerHTML="";
  DATA.forEach((t,i)=>{
    const d=document.createElement('div');d.className="tab"+(i===idx&&!showResults?" active":"");
    d.innerHTML=`${t.id}<span class="dot ${complete(t)?'done':''}">${complete(t)?'✓':'·'}</span>`;
    d.onclick=()=>{idx=i;showResults=false;render();};
    el.appendChild(d);
  });
}
function updateProgress(){
  const done=DATA.filter(complete).length;
  document.getElementById('progress').textContent=`${reviewer}: ${done}/${DATA.length}`;
}

function render(){
  renderTabs();updateProgress();
  const main=document.getElementById('main');
  if(showResults){main.innerHTML=resultsView();return;}
  const t=DATA[idx],x=ts(t);
  const subtabs=`<div class="subtabs">
    <div class="subtab ${sub==='score'?'active':''}" onclick="setSub('score')">📝 Answers &amp; Score</div>
    <div class="subtab ${sub==='video'?'active':''}" onclick="setSub('video')">▶ Video</div></div>`;
  let body="";
  if(sub==='score'){
    const ans=SYSTEMS.map(sys=>
      `<div class="ans ${sys==='Boa'?'A':'B'}"><div class="h">${sys}</div><div class="md">${md(t.answers[sys])}</div></div>`).join("");
    const rows=t.criteria.map((cr,ci)=>{
      const cells=SYSTEMS.map(sys=>{const v=x[sys][ci];
        return `<td class="sc">${seg(t.id,sys,ci,v)}</td>`;}).join("");
      return `<tr><td class="crit"><b>${esc(cr.c)}</b><div class="ek">${esc(cr.q)}</div></td>${cells}</tr>`;}).join("");
    const tot=SYSTEMS.map(sys=>{const s=x[sys].reduce((a,v)=>a+(v===1?1:0),0);
      return `<td class="sc">${s} / ${t.criteria.length}</td>`;}).join("");
    body=`<div class="answers">${ans}</div>
      <table><thead><tr><th>Criterion / Evaluator question</th>${SYSTEMS.map(s=>`<th class="sc">${s}</th>`).join("")}</tr></thead>
      <tbody>${rows}<tr class="totrow"><td>Total</td>${tot}</tr></tbody></table>`;
  } else {
    body=t.videoFiles.map(v=>`<div class="vid-wrap"><div class="lbl">${esc(v.name)}</div>
      <video controls preload="metadata"><source src="${v.src}" type="video/mp4"></video>
      <div class="vid-fallback">If it doesn't play: <a href="${v.src}" target="_blank">open ${esc(v.name)} in a new tab</a></div></div>`).join("")
      || "<p>No video files found for this task.</p>";
  }
  main.innerHTML=`<div class="qhead"><div><h2>${esc(t.title)}</h2><div class="ref">${t.id} · ${esc(t.videos)} · ${t.criteria.length} criteria</div></div></div>
    ${subtabs}${body}
    <div class="navbtns"><button onclick="go(-1)">← Prev</button><button onclick="go(1)" class="primary">Next →</button></div>`;
}
function seg(taskId,sys,ci,v){return `<span class="seg">
  <button class="${v===0?'on0':''}" onclick="setScore('${taskId}','${sys}',${ci},0)">False</button>
  <button class="${v===1?'on1':''}" onclick="setScore('${taskId}','${sys}',${ci},1)">True</button></span>`;}
window.setScore=function(taskId,sys,ci,v){const t=DATA.find(x=>x.id===taskId);const x=ts(t);
  x[sys][ci]=(x[sys][ci]===v?null:v);save();render();};
window.setSub=function(s){sub=s;render();};
window.go=function(d){idx=Math.max(0,Math.min(DATA.length-1,idx+d));showResults=false;render();scrollTo(0,0);};

function totals(rv){const r=scores[rv]||{};const out={Boa:0,"Dola-Seed":0,max:0};
  DATA.forEach(t=>{out.max+=t.criteria.length;const x=r[t.id]||{};
    SYSTEMS.forEach(s=>{(x[s]||[]).forEach(v=>{if(v===1)out[s]++;});});});return out;}
function resultsView(){
  let rows="";["Reviewer 1","Reviewer 2"].forEach(rv=>{const t=totals(rv);
    rows+=`<tr><td>${rv}</td><td class="sc">${t.Boa}</td><td class="sc">${t["Dola-Seed"]}</td><td class="sc">${t.max}</td></tr>`;});
  const c=totals("Reviewer 1"),d=totals("Reviewer 2");
  const cb=c.Boa+d.Boa,cd=c["Dola-Seed"]+d["Dola-Seed"],cm=c.max+d.max;
  rows+=`<tr class="totrow"><td>Combined</td><td class="sc">${cb}</td><td class="sc">${cd}</td><td class="sc">${cm}</td></tr>`;
  return `<div class="results"><div class="qhead"><h2>Results</h2></div>
    <p style="color:var(--muted);font-size:.85rem;margin-bottom:.8rem">Criteria passed (1s) per system. Combined = both reviewers summed. Export CSV for the consensus pass.</p>
    <table><thead><tr><th>Reviewer</th><th class="sc">Boa</th><th class="sc">Dola-Seed</th><th class="sc">Max</th></tr></thead><tbody>${rows}</tbody></table>
    <div class="navbtns"><button onclick="showResults=false;render()">← Back to scoring</button></div></div>`;
}

function dl(name,content,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;a.click();}
function exportCSV(){
  const q=s=>`"${String(s==null?"":s).replace(/"/g,'""')}"`;
  const lines=[];
  ["Reviewer 1","Reviewer 2"].forEach((rv,ri)=>{
    if(ri>0)lines.push("");
    lines.push(q(rv));
    lines.push(["Question","Criterion","Evaluator question",...SYSTEMS].map(q).join(","));
    const r=scores[rv]||{};
    const grand={};SYSTEMS.forEach(s=>grand[s]=0);
    DATA.forEach(t=>{
      const x=r[t.id]||{};
      const qt={};SYSTEMS.forEach(s=>qt[s]=0);
      t.criteria.forEach((cr,ci)=>{
        const cells=SYSTEMS.map(s=>{const v=(x[s]||[])[ci];if(v===1){qt[s]++;grand[s]++;}return v===null||v===undefined?"":v;});
        lines.push([q(t.title),q(cr.c),q(cr.q),...cells].join(","));
      });
      lines.push([q(t.id+" — Total"),"","",...SYSTEMS.map(s=>qt[s])].join(","));
    });
    lines.push([q("GRAND TOTAL"),"","",...SYSTEMS.map(s=>grand[s])].join(","));
  });
  dl("mgvau-v2-scores.csv",lines.join("\n"),"text/csv");}

document.getElementById('reviewer').onchange=e=>{reviewer=e.target.value;render();};
document.getElementById('resultsBtn').onclick=()=>{showResults=true;render();scrollTo(0,0);};
document.getElementById('exportJson').onclick=()=>dl("mgvau-v2-scores.json",JSON.stringify(scores,null,2),"application/json");
document.getElementById('exportCsv').onclick=exportCSV;
render();
</script>
</body>
</html>"""


def main():
    tasks = collect()
    blob = json.dumps(tasks, ensure_ascii=False).replace("</", "<\\/")
    OUT.write_text(HTML.replace("__DATA__", blob), encoding="utf-8")
    nvid = sum(len(t["videoFiles"]) for t in tasks)
    print(f"Wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB, {len(tasks)} tasks, {nvid} video refs)")


if __name__ == "__main__":
    main()
