"use strict";
const el = id => document.getElementById(id);
const repo = "wangyh775/dalunwen";
const query = new URLSearchParams(location.search);
let manifest = null, selected = query.get("v") || "main";
let mode = query.get("mode") || "auto";
let renderKey = "", frames = [], loading = false, live = null, lastLive = 0, liveBusy = false;
const labels = {auto:"自动选择最新预览",full:"完整验证版",quick:"快速预览（未完整验证）",
  diff:"累计修订标记 · PR 基线",compare:"PR 基线 / 修改后 · 双栏",
  previous:"上次完整预览 / 本次 · 双栏",incremental:"增量修订标记 · 上次完整版"};
const safeStore = {
  get(k) { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch (_) { return null; } },
  set(k,v) { try { localStorage.setItem(k,JSON.stringify(v)); } catch (_) {} }
};
function option(select, value, label) {
  const o = document.createElement("option"); o.value=value; o.textContent=label; select.append(o);
}
function selectedEntry() { return manifest?.entries.find(e=>e.id===selected); }
function currentBuild(b,e) { return !!b && (e.kind==="pr" ? b.head===e.head && b.base===e.base : b.source===e.head || e.kind==="tag"); }
function autoBuild(e) {
  const effective=live?.id===e.id?{...e,head:live.head,base:live.base}:e;
  if (currentBuild(e.full,effective)) return e.full;
  if (currentBuild(e.quick,effective)) return e.quick;
  if (e.full && e.quick) return (e.quick.built_at||"")>(e.full.built_at||"")?e.quick:e.full;
  return e.full || e.quick;
}
function available(e) {
  const a=["auto"];
  if(e.full?.files.full) a.push("full");
  if(e.quick?.files.full) a.push("quick");
  if(e.full?.files.diff) a.push("diff");
  if(e.full?.files.base) a.push("compare");
  if(e.full?.files.previous) a.push("previous");
  if(e.full?.files.incremental) a.push("incremental");
  return a;
}
function sourceFor(file) {
  const u=new URL(file.path,location.href);u.searchParams.set("rev",file.sha);return u;
}
function stateKey(side) { return "dalunwen-reader-v1:"+selected+":"+mode+":"+side; }
function position(f) {
  try {
    const a=f.frame.contentWindow.PDFViewerApplication;
    if (!a?.pdfDocument) return;
    const p=a.pdfViewer.currentPageNumber, z=a.pdfViewer.currentScaleValue;
    if(Number.isInteger(p)&&p>0) safeStore.set(f.key,{page:p,zoom:z});
  } catch (_) {}
}
function savePositions(){frames.forEach(position);}
function viewerURL(file, key) {
  const url=new URL("vendor/pdfjs/web/viewer.html",location.href);
  url.searchParams.set("file",sourceFor(file).href);
  const state=safeStore.get(key);
  const hash=new URLSearchParams();
  hash.set("page",String(Math.max(1,Number(state?.page)||1)));
  const scale=String(state?.zoom||"page-width");
  hash.set("zoom",/^(?:page-width|page-fit|auto|page-actual|\d+(?:\.\d+)?)$/.test(scale)?(Number(scale)>0?String(Number(scale)*100):scale):"page-width");
  url.hash=hash.toString(); return url.href;
}
function pane(title,file,side) {
  const box=document.createElement("article");box.className="pane";
  const bar=document.createElement("div");bar.className="pane-title";
  const text=document.createElement("span");text.textContent=title;
  const link=document.createElement("a");link.href=sourceFor(file);link.textContent="打开原 PDF ↗";link.target="_blank";link.rel="noopener";
  bar.append(text,link);
  const frame=document.createElement("iframe");frame.title=title+" PDF";frame.loading="eager";
  const key=stateKey(side);
  frame.src=viewerURL(file,key);box.append(bar,frame);el("panes").append(box);
  const record={frame,key};frames.push(record);
  frame.addEventListener("load",()=>attachOutline(record,side));
}
async function attachOutline(record,side) {
  if(side!=="right") return;
  try {
    const a=record.frame.contentWindow.PDFViewerApplication;
    if(!a) return;
    await a.initializedPromise;
    const load=async()=>{
      if(!frames.includes(record)) return;
      const outline=await a.pdfDocument?.getOutline();
      const select=el("chapter");select.replaceChildren();option(select,"","PDF 书签 / 目录");
      const dests=[];
      function walk(items,depth=0){
        for(const item of items||[]){
          if(item.dest && depth<3){dests.push(item.dest);option(select,String(dests.length),"\u00a0".repeat(depth*2)+item.title);}
          if(depth<2) walk(item.items,depth+1);
        }
      }
      walk(outline);select.onchange=()=>{
        const dest=dests[Number(select.value)-1];
        if(dest) a.pdfLinkService.goToDestination(dest);
      };
    };
    if(a.pdfDocument) await load();
    a.eventBus.on("documentloaded",()=>load().catch(()=>{}));
  } catch (_) { /* The PDF.js sidebar remains available. */ }
}
function describe(e,b) {
  const latest=live?.id===e.id ? live : e;
  const match=currentBuild(b,{...e,head:latest.head,base:latest.base});
  const status=b?.mode==="quick"?"快速预览 · 未通过完整门禁":b?"完整构建通过":"等待首次构建";
  const liveStatus=live?.id===e.id && live.runs?.length ? " · "+live.runs.join(" / ") : "";
  el("status").textContent=status+(b&&!match&&e.kind!=="tag"?" · 当前显示旧版本":"")+liveStatus;
  el("build-info").textContent=b?"源提交 "+b.source.slice(0,10)+(b.base?" · 基线 "+b.base.slice(0,10):"")+(b.built_at?" · "+b.built_at.replace("T"," ").slice(0,19)+" UTC":""):"暂无 PDF";
  const warn=[];
  if(b&&!match&&e.kind!=="tag") warn.push("最新提交尚未发布；保留上次成功 PDF，不代表本次通过。");
  if(b?.mode==="quick") warn.push("快速预览仅检查 PDF 与最终编译日志，合并仍须等待 Thesis build gate。");
  if(mode==="previous"||mode==="incremental") warn.push("对照基准为上次成功的完整预览，不是每一次快速预览。");
  if(mode==="compare") warn.push("左右 PDF 对应 PR 固定基线与当前修改版，分页可能不同。");
  el("notice").hidden=!warn.length;el("notice").textContent=warn.join(" ");
  const pr=el("pr-link");pr.hidden=e.kind!=="pr";if(!pr.hidden)pr.href="https://github.com/"+repo+"/pull/"+e.number;
  const run=el("run-link");run.hidden=!b?.run;if(!run.hidden)run.href="https://github.com/"+repo+"/actions/runs/"+b.run;
}
function syncURL(){
  const q=new URLSearchParams();q.set("v",selected);q.set("mode",mode);
  history.replaceState(null,"","?"+q.toString());
}
function render(){
  const e=selectedEntry();
  if(!e){savePositions();frames=[];el("panes").replaceChildren();el("status").textContent="暂无可用版本";return;}
  const avail=available(e);if(!avail.includes(mode))mode="auto";
  const select=el("mode");select.replaceChildren();avail.forEach(v=>option(select,v,labels[v]));select.value=mode;
  const b=mode==="quick"?e.quick:mode==="auto"?autoBuild(e):e.full;
  describe(e,b);syncURL();
  let items=[];
  if(b){
    const f=b.files;
    if(mode==="compare")items=[["PR 基线 · "+b.base.slice(0,8),f.base],["修改后",f.full]];
    else if(mode==="previous")items=[["上次完整预览 · "+(b.previous_source||"").slice(0,8),f.previous],["本次完整预览",f.full]];
    else if(mode==="diff")items=[["累计修订版",f.diff]];
    else if(mode==="incremental")items=[["增量修订版",f.incremental]];
    else items=[[b.mode==="quick"?"快速预览":"完整论文",f.full]];
  }
  items=items.filter(x=>x[1]);
  const key=JSON.stringify([selected,mode,items.map(x=>[x[1].path,x[1].sha])]);
  const download=el("download");download.hidden=!items.length;if(items.length)download.href=sourceFor(items.at(-1)[1]);
  if(key===renderKey)return;
  savePositions();renderKey=key;frames=[];el("panes").replaceChildren();el("chapter").replaceChildren();option(el("chapter"),"","PDF 书签 / 目录");
  el("panes").classList.toggle("two",items.length===2);
  items.forEach((x,i)=>pane(x[0],x[1],i===items.length-1?"right":"left"));
}
async function liveStatus(force=false){
  const e=selectedEntry();if(!e||e.kind!=="pr"||document.hidden||liveBusy)return;
  if(!force&&Date.now()-lastLive<90000)return;
  lastLive=Date.now();liveBusy=true;
  try{
    const api="https://api.github.com/repos/"+repo;
    const p=await fetch(api+"/pulls/"+e.number,{cache:"no-store"});
    if(!p.ok)return;
    const pr=await p.json();const runs=[];
    const r=await fetch(api+"/actions/runs?head_sha="+encodeURIComponent(pr.head.sha)+"&event=pull_request&per_page=20",{cache:"no-store"});
    if(r.ok){
      const data=await r.json();
      for(const name of ["Thesis quick preview","Thesis CI"]){
        const item=data.workflow_runs?.find(w=>w.name===name);
        if(item)runs.push((name==="Thesis CI"?"完整 CI":"快速预览")+": "+(item.status==="completed"?(item.conclusion||"完成"):item.status));
      }
    }
    if(selected===e.id){live={id:e.id,head:pr.head.sha,base:pr.base.sha,runs};render();}
  }catch(_){/* Index remains available if public GitHub API is rate limited. */}finally{liveBusy=false;}
}
async function refresh(force=false){
  if(loading)return;loading=true;
  try{
    const r=await fetch("manifest.json?t="+Date.now(),{cache:"no-store"});
    if(!r.ok)throw Error("索引尚未部署");
    const data=await r.json();
    if(data.schema!==1||!Array.isArray(data.entries))throw Error("索引版本不支持");
    manifest=data;
    const versions=el("version");versions.replaceChildren();
    data.entries.forEach(e=>option(versions,e.id,e.title));
    if(!selectedEntry())selected=data.entries[0]?.id||"main";
    versions.value=selected;
    render();void liveStatus(force);
  }catch(err){
    el("status").textContent="索引加载失败："+err.message+"；保留已打开的 PDF。";
  }finally{loading=false;}
}
el("version").addEventListener("change",()=>{savePositions();selected=el("version").value;mode="auto";live=null;lastLive=0;render();void liveStatus(true);});
el("mode").addEventListener("change",()=>{savePositions();mode=el("mode").value;render();});
el("refresh").addEventListener("click",()=>refresh(true));
el("auto").checked=safeStore.get("dalunwen-auto")!==false;
el("auto").addEventListener("change",()=>safeStore.set("dalunwen-auto",el("auto").checked));
window.addEventListener("pagehide",savePositions);
setInterval(savePositions,3000);
setInterval(()=>{if(el("auto").checked&&!document.hidden)void refresh();},30000);
void refresh(true);
