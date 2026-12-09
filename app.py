<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Jimma District - KPI App</title>
<style>
*{box-sizing:border-box}body{font-family:Arial;margin:0;background:#f2f4f7;color:#111}
header{background:#0b6b3a;color:#fff;padding:14px;text-align:center}
header h2{margin:0;font-size:18px}header p{margin:4px 0 0;font-size:12px;opacity:.9}
.wrap{max-width:520px;margin:12px auto;padding:0 12px 30px}
.card{background:#fff;border-radius:12px;padding:14px;margin-bottom:12px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
label{font-size:13px;font-weight:bold;display:block;margin:10px 0 4px}
input,select,textarea{width:100%;padding:11px;border:1px solid #ddd;border-radius:8px;font-size:14px}
button{width:100%;padding:12px;border:0;border-radius:9px;background:#0b6b3a;color:#fff;font-size:15px;font-weight:bold;margin-top:10px;cursor:pointer}
button.sec{background:#eee;color:#111}button.red{background:#c0392b}button.orange{background:#e67e22}
.tabs{display:flex;gap:8px}.tabs button{flex:1;background:#ddd;color:#111}.tabs button.on{background:#0b6b3a;color:#fff}
.row{display:flex;gap:8px}.row>*{flex:1}
.item{border:1px solid #eee;border-radius:10px;padding:10px;margin-top:10px}
.badge{display:inline-block;padding:3px 8px;border-radius:20px;font-size:11px;font-weight:bold}
.wait{background:#fef3c7}.ok{background:#d1fae5}.no{background:#fee2e2}
.small{font-size:12px;color:#666}.big{font-size:22px;font-weight:bold}
.kpiGrid{display:grid;grid-template-columns:1fr 1fr;gap:8px}.kpiGrid button{background:#f0fdf4;color:#111;border:2px solid #ddd}.kpiGrid button.on{border-color:#0b6b3a;background:#d1fae5}
#cloudBox{background:#fff7ed;border:1px dashed #e67e22}
</style></head>
<body>
<header><h2>🏦 Jimma District - KPI App</h2><p>Staff → BM → Director • All Phones • Same Cloud</p></header>
<div class="wrap">

<div class="card" id="cloudBox">
<b>☁️ CLOUD - Share ONE TIME Only</b>
<p class="small" id="cloudStatus">Connecting...</p>
<label>Your Cloud Code</label>
<input id="pantryId" readonly placeholder="Creating...">
<div class="row"><button class="sec" onclick="copyCode()">📋 Copy Code</button><button class="sec" onclick="shareCode()">📤 Share WhatsApp</button></div>
<label>Join Another Cloud Code (Staff / BM paste here)</label>
<input id="joinCode" placeholder="Paste JIMMA code here">
<button onclick="joinCloud()">JOIN CLOUD</button>
<p class="small">Staff + BM paste the code YOU send them ONE TIME. After that, no code needed.</p>
</div>

<div class="card">
<div class="tabs">
<button id="tStaff" class="on" onclick="setRole('staff')">👤 Staff</button>
<button id="tBM" onclick="setRole('bm')">👨‍💼 BM</button>
<button id="tDir" onclick="setRole('director')">👑 Director</button>
</div>
<label>Branch</label><select id="branch"><option>Agaro</option><option>Bedele</option><option>Jimma</option><option>Limu</option><option>Seka</option><option>Yebu</option></select>
<label>Your Name</label><input id="staffName" placeholder="e.g. Abebe">
<label>Date</label><input id="date" type="date">
</div>

<!-- STAFF -->
<div class="card" id="staffCard">
<b>📝 Staff - Post Today's Work</b>
<label>Select KPI - Tap One</label>
<div class="kpiGrid" id="kpiGrid"></div>
<label id="kpiLabel">Deposit (Birr)</label>
<label>Target</label><input id="target" type="number" placeholder="Target">
<label>Actual / Achievement</label><input id="actual" type="number" placeholder="Actual">
<label>Document / Remark (optional)</label><input id="doc" placeholder="e.g. Receipt No, Customer Name">
<div class="big" id="pctShow">0% - 0 / 0</div>
<button onclick="postReport()">🚀 POST TO BM</button>
<p class="small" id="postMsg"></p>
</div>

<!-- BM -->
<div class="card" id="bmCard" style="display:none">
<b>👨‍💼 BM - Approve Staff Posts</b>
<p class="small">Tap CORRECT if true, NOT CORRECT if wrong. Director sees ONLY CORRECT.</p>
<div id="bmList"></div>
</div>

<!-- DIRECTOR -->
<div class="card" id="dirCard" style="display:none">
<b>👑 Director - Approved Only</b>
<div class="row"><button class="sec" onclick="filterDir('all')">All Branches</button><button class="sec" onclick="filterDir('branch')">My Branch</button></div>
<label>Filter by Branch</label><select id="dirBranch" onchange="renderDir()"><option value="">All Branches</option><option>Agaro</option><option>Bedele</option><option>Jimma</option><option>Limu</option><option>Seka</option><option>Yebu</option></select>
<div id="dirSummary"></div>
<div id="dirList"></div>
<button class="orange" onclick="exportExcel()">📊 Export Excel</button>
<button class="sec" onclick="exportPDF()">📄 Export PDF / Print</button>
</div>

<div class="card"><b>📋 My / All Reports</b><div id="allList"></div><button class="red" onclick="clearAll()">Clear All (Director Only)</button></div>

</div>
<script>
const KPIS=[
{name:"Deposit",unit:"Birr"},{name:"Customer",unit:"No"},{name:"Mobile Banking",unit:"No"},
{name:"Merchants",unit:"No"},{name:"DFS Disbursement",unit:"Birr"},{name:"DFS Collection",unit:"Birr"},
{name:"FCY",unit:"USD"},{name:"HR - Attendance / Leave",unit:"No"}];
let role='staff', selectedKPI=KPIS[0], reports=[], dirFilter='';
let pantryId=localStorage.getItem('jimma_pantry')||'';

document.getElementById('date').value=new Date().toISOString().slice(0,10);
document.getElementById('kpiGrid').innerHTML=KPIS.map((k,i)=>`<button id="k${i}" onclick="selKPI(${i})">${k.name}<br><small>${k.unit}</small></button>`).join('');
selKPI(0);
function selKPI(i){selectedKPI=KPIS[i];KPIS.forEach((k,j)=>document.getElementById('k'+j).classList.toggle('on',i===j));document.getElementById('kpiLabel').innerText=selectedKPI.name+' ('+selectedKPI.unit+')';calc();}
function calc(){let t=+document.getElementById('target').value||0,a=+document.getElementById('actual').value||0,p=t?Math.round(a/t*100):0;document.getElementById('pctShow').innerText=p+'% - '+a+' / '+t;}
document.getElementById('target').oninput=calc;document.getElementById('actual').oninput=calc;

async function initCloud(){
 if(!pantryId){
  document.getElementById('cloudStatus').innerText='Creating your Cloud... Please wait...';
  try{let r=await fetch('https://getpantry.cloud/apiv1/pantry',{method:'POST'});let j=await r.json();pantryId=j.id;localStorage.setItem('jimma_pantry',pantryId);
  await saveCloud([]);}catch(e){document.getElementById('cloudStatus').innerText='No Internet. Check internet and Refresh.';return;}
 }
 document.getElementById('pantryId').value=pantryId;
 document.getElementById('cloudStatus').innerText='✅ Connected! Share this Code ONE TIME to Staff + BM';
 loadCloud(); setInterval(loadCloud,8000);
}
async function saveCloud(data){await fetch(`https://getpantry.cloud/apiv1/pantry/${pantryId}/basket/reports`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({reports:data})});}
async function loadCloud(){if(!pantryId)return;try{let r=await fetch(`https://getpantry.cloud/apiv1/pantry/${pantryId}/basket/reports`);if(!r.ok)return;let j=await r.json();reports=j.reports||[];renderAll();}catch(e){}}
function copyCode(){let v=document.getElementById('pantryId').value;navigator.clipboard.writeText(v);alert('Copied! Send to Staff + BM');}
function shareCode(){let v=document.getElementById('pantryId').value;window.open('https://wa.me/?text='+encodeURIComponent('Jimma KPI App - Join Cloud Code: '+v+' - Open App, Paste Code, Click JOIN'));}
async function joinCloud(){let c=document.getElementById('joinCode').value.trim();if(!c)return alert('Paste Code');pantryId=c;localStorage.setItem('jimma_pantry',pantryId);document.getElementById('pantryId').value=c;await loadCloud();alert('Joined! Now you see same data.');}
function setRole(r){role=r;['tStaff','tBM','tDir'].forEach(id=>document.getElementById(id).classList.remove('on'));document.getElementById(r==='staff'?'tStaff':r==='bm'?'tBM':'tDir').classList.add('on');document.getElementById('staffCard').style.display=r==='staff'?'block':'none';document.getElementById('bmCard').style.display=r==='bm'?'block':'none';document.getElementById('dirCard').style.display=r==='director'?'block':'none';renderAll();}
async function postReport(){
 let name=document.getElementById('staffName').value.trim();if(!name)return alert('Enter Your Name');
 let t=+document.getElementById('target').value||0,a=+document.getElementById('actual').value||0;
 if(!t&&!a)return alert('Enter Target and Actual');
 let p=t?Math.round(a/t*100):0;
 reports.unshift({id:Date.now(),date:document.getElementById('date').value,branch:document.getElementById('branch').value,staff:name,kpi:selectedKPI.name,unit:selectedKPI.unit,target:t,actual:a,pct:p,doc:document.getElementById('doc').value,bm:'WAIT'});
 await saveCloud(reports);document.getElementById('postMsg').innerText='✅ Posted! BM will see it now.';document.getElementById('actual').value='';document.getElementById('doc').value='';renderAll();
}
async function approve(id,st){let r=reports.find(x=>x.id===id);if(r){r.bm=st;await saveCloud(reports);renderAll();}}
function renderAll(){
 let html='';
 reports.forEach(r=>{let cls=r.bm==='WAIT'?'wait':r.bm==='CORRECT'?'ok':'no';html+=`<div class="item"><span class="badge ${cls}">${r.bm}</span> <b>${r.kpi}</b> - ${r.branch} - ${r.staff}<br><span class="small">${r.date} • ${r.doc||''}</span><br><b>${r.actual} ${r.unit} / ${r.target} = ${r.pct}%</b></div>`;});
 document.getElementById('allList').innerHTML=html||'No reports yet';
 let bmHtml='';reports.filter(r=>r.bm==='WAIT').forEach(r=>{bmHtml+=`<div class="item"><b>${r.kpi}</b> - ${r.branch} - ${r.staff}<br><span class="small">${r.date} • ${r.doc||''}</span><br><b>${r.actual} ${r.unit} / ${r.target} = ${r.pct}%</b><div class="row"><button onclick="approve(${r.id},'CORRECT')">✅ CORRECT</button><button class="red" onclick="approve(${r.id},'NOT CORRECT')">❌ NOT CORRECT</button></div></div>`;});
 document.getElementById('bmList').innerHTML=bmHtml||'No waiting posts. All checked!';
 renderDir();
}
function filterDir(m){dirFilter=m;renderDir();}
function renderDir(){
 let list=reports.filter(r=>r.bm==='CORRECT');
 if(dirFilter==='branch')list=list.filter(r=>r.branch===document.getElementById('branch').value);
 if(document.getElementById('dirBranch').value)list=list.filter(r=>r.branch===document.getElementById('dirBranch').value);
 let sum={};list.forEach(r=>{sum[r.kpi]=(sum[r.kpi]||0)+r.actual;});
 let sHtml='<b>District Summary (Approved Only)</b><br>';for(let k in sum)sHtml+=`• ${k}: <b>${sum[k]}</b><br>`;
 document.getElementById('dirSummary').innerHTML=sHtml;
 document.getElementById('dirList').innerHTML=list.map(r=>`<div class="item"><b>${r.kpi}</b> - ${r.branch} - ${r.staff}<br><span class="small">${r.date}</span><br><b>${r.actual} ${r.unit} / ${r.target} = ${r.pct}%</b></div>`).join('')||'No approved yet';
}
function exportExcel(){let list=reports.filter(r=>r.bm==='CORRECT');let csv='Date,Branch,Staff,KPI,Target,Actual,Percent,Doc\n'+list.map(r=>[r.date,r.branch,r.staff,r.kpi,r.target,r.actual,r.pct,r.doc].join(',')).join('\n');let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='Jimma-Approved.csv';a.click();}
function exportPDF(){window.print();}
async function clearAll(){if(!confirm('Clear all?'))return;reports=[];await saveCloud(reports);renderAll();}
initCloud();
</script></body></html>