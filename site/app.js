"use strict";
const el = id => document.getElementById(id);
const repo = "wangyh775/dalunwen";
const query = new URLSearchParams(location.search);
let manifest = null, selected = query.get("v") || "main";
const release=document.documentElement.dataset.release;
let mode = query.get("mode") || "auto";
let split=50, syncBusy=false;
let renderKey = "", frames = [], loading = false, live = null, lastLive = 0, liveBusy = false;
const labels={auto:"正文 · 最新",full:"完整版",quick:"快速版",diff:"Diff 修订版",compare:"基线双栏",previous:"上次双栏",incremental:"增量 Diff"};
const unavailable={full:"尚无完整构建",quick:"尚无快速预览",diff:"需要已生成的累计 latexdiff",compare:"需要精确基线 PDF",previous:"需要上一份完整预览 PDF",incremental:"需要已生成的增量 latexdiff"};
const safeStore = {
  get(k) { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch (_) { return null; } },
  set(k,v) { try { localStorage.setItem(k,JSON.stringify(v)); } catch (_) {} }
};
function option(select, value, label) {
  const o = document.createElement("option"); o.value=value; o.textContent=label; select.append(o);
}
function selectedEntry() { return manifest?.entries.find(e=>e.id===selected); }
function currentBuild(b,e) { return !!b && (e.kind==="pr" ? b.head===e.head && b.base===e.base : b.source===e.head || e.kind==="tag" || e.kind==="merged_pr"); }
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
  frame.addEventListener("load",()=>{void attachOutline(record,side);void attachSync(record);});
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
  const status=b?.mode==="quick"?"快速预览 · 未执行完整门禁":b?"完整构建通过":"等待首次构建";
  el("current-title").textContent=e.title;
  const liveStatus=live?.id===e.id && live.runs?.length ? " · "+live.runs.join(" / ") : "";
  el("status").textContent=status+(b&&!match&&e.kind!=="tag"?" · 当前显示旧版本":"")+liveStatus;
  el("status").title=el("status").textContent;
  el("build-info").textContent=b?"源提交 "+b.source.slice(0,10)+(b.base?" · 基线 "+b.base.slice(0,10):"")+(b.built_at?" · "+b.built_at.replace("T"," ").slice(0,19)+" UTC":""):"暂无 PDF";
  const warn=[];
  if(b&&!match&&e.kind!=="tag") warn.push("最新提交尚未发布；保留上次成功 PDF，不代表本次通过。");
  if(b?.mode==="quick") warn.push("快速预览仅检查 PDF 与最终编译日志，合并仍须等待 Thesis build gate。");
  if(mode==="previous"||mode==="incremental") warn.push("对照基准为上次成功的完整预览，不是每一次快速预览。");
  if(mode==="compare") warn.push("左右 PDF 对应 PR 固定基线与当前修改版，分页可能不同。");
  if(e.kind==="merged_pr" && (!e.full?.head || e.full.head!==e.head)) warn.push("历史 PDF 是合并前最后成功预览，可能并非最终合并提交。");
  el("notice").hidden=!warn.length;el("notice").textContent=warn.join(" ");
  const pr=el("pr-link");pr.hidden=!["pr","merged_pr"].includes(e.kind);if(!pr.hidden)pr.href="https://github.com/"+repo+"/pull/"+e.number;
  const run=el("run-link");run.hidden=!b?.run;if(!run.hidden)run.href="https://github.com/"+repo+"/actions/runs/"+b.run;
}
function syncURL(){
  const q=new URLSearchParams();q.set("v",selected);q.set("mode",mode);
  history.replaceState(null,"","?"+q.toString());
  safeStore.set("dalunwen-last",{selected,mode});
}
function render(){
  const e=selectedEntry();
  if(!e){savePositions();frames=[];el("panes").replaceChildren();el("status").textContent="暂无可用版本";return;}
  const avail=available(e);if(!avail.includes(mode))mode="auto";
  renderModes(avail);
  renderVersions();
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
  el("compare-tools").hidden=items.length!==2;
  if(key===renderKey)return;
  savePositions();renderKey=key;frames=[];el("panes").replaceChildren();el("chapter").replaceChildren();option(el("chapter"),"","PDF 书签 / 目录");
  el("panes").classList.toggle("two",items.length===2);
  items.forEach((x,i)=>{if(i===1)addSplitter();pane(x[0],x[1],i===items.length-1?"right":"left");});
  if(!items.length){const p=document.createElement("p");p.className="empty";p.textContent="当前版本尚无已发布 PDF。请查看构建日志，或选择其他版本。";el("panes").append(p);}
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
function bootFailure(reason){
  if(typeof window.reviewBootFailure==="function")window.reviewBootFailure(reason);
  else {const status=el("status");if(status)status.textContent="加载失败："+String(reason);}
}
async function fetchIndex(){
  const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),12000);
  try{
    const url=new URL("manifest.json",location.href);url.searchParams.set("t",Date.now());
    const r=await fetch(url,{cache:"no-store",signal:controller.signal});
    if(!r.ok)throw Error("索引请求 HTTP "+r.status);
    const data=await r.json();
    if(data.schema!==1||!Array.isArray(data.entries)||!data.entries.length)throw Error("索引格式不支持或无版本");
    if(data.release!==release)throw Error("页面与版本索引不一致；请重新加载页面");
    if(!data.entries.every(e=>e&&typeof e.id==="string"&&typeof e.title==="string"&&["main","pr","merged_pr","tag"].includes(e.kind)))throw Error("索引条目无效");
    return data;
  }catch(err){if(err.name==="AbortError")throw Error("索引请求超时（12 秒）");throw err;}
  finally{clearTimeout(timeout);}
}
async function refresh(force=false){
  if(loading)return;loading=true;
  try{
    if(force&&!manifest)el("status").textContent="读取版本索引…";
    const data=await fetchIndex();
    manifest=data;
    if(!selectedEntry())selected=data.entries[0]?.id||"main";
    render();
    document.documentElement.dataset.boot="ready";
    el("startup-fallback").hidden=true;
    void liveStatus(force);
  }catch(err){
    if(frames.length && document.documentElement.dataset.boot==="ready"){
      el("status").textContent="索引更新失败："+err.message+"；保留已打开的 PDF。";
      el("status").title=el("status").textContent;
    }else bootFailure(err.message||String(err));
  }finally{loading=false;}
}
function chooseVersion(id){
  if(id===selected){if(matchMedia("(max-width:700px)").matches)setSidebar(false);return;}
  savePositions();selected=id;mode="auto";live=null;lastLive=0;
  if(matchMedia("(max-width:700px)").matches)setSidebar(false);
  render();void liveStatus(true);
}
function renderVersions(){
  const root=el("versions"),search=el("version-search").value.trim().toLowerCase();
  const active=document.activeElement?.dataset?.version;
  root.replaceChildren();el("version-count").textContent=String(manifest?.entries.length||0);
  const groups=[["main","稳定版本"],["pr","进行中的 PR"],["merged_pr","已合并 PR"],["tag","里程碑"]];
  for(const [kind,title] of groups){
    const heading=document.createElement("div");heading.className="section-heading";heading.textContent=title;
    const entries=manifest.entries.filter(e=>e.kind===kind&&(!search||(e.title+" "+e.id).toLowerCase().includes(search)));
    if(!entries.length){if(search)continue;root.append(heading);const msg=document.createElement("p");msg.className="hint";msg.textContent="暂无版本";root.append(msg);continue;}
    root.append(heading);
    for(const e of entries){
      const b=document.createElement("button");b.className="version-button";b.type="button";b.dataset.version=e.id;b.setAttribute("aria-current",String(e.id===selected));b.textContent=e.title;
      const small=document.createElement("small");small.textContent=(e.full?.files.diff?"Diff · ":"")+(e.full?.files.base?"双栏 · ":"")+(e.kind==="merged_pr"?"合并前归档":e.draft?"Draft":e.full?"已构建":e.quick?"快速预览":"等待构建");
      b.append(small);b.addEventListener("click",()=>chooseVersion(e.id));root.append(b);
    }
  }
  if(active)Array.from(root.querySelectorAll("button")).find(b=>b.dataset.version===active)?.focus({preventScroll:true});
}
function renderModes(avail){
  const root=el("modes"),active=document.activeElement?.dataset?.mode;root.replaceChildren();
  for(const value of Object.keys(labels)){
    const b=document.createElement("button");b.type="button";b.className="mode-tab";b.dataset.mode=value;b.textContent=labels[value];b.disabled=!avail.includes(value);
    b.title=b.disabled?(unavailable[value]||"暂无产物"):labels[value];b.setAttribute("aria-pressed",String(mode===value));
    b.addEventListener("click",()=>{if(mode!==value){savePositions();mode=value;render();}});root.append(b);
  }
  if(active)Array.from(root.querySelectorAll("button")).find(b=>b.dataset.mode===active&&!b.disabled)?.focus({preventScroll:true});
}
function setSidebar(open,remember=true){
  document.body.classList.toggle("sidebar-hidden",!open);el("sidebar-toggle").setAttribute("aria-expanded",String(open));
  if(remember)safeStore.set("dalunwen-sidebar",open);
}
function setZen(on){
  document.body.classList.toggle("zen",on);el("exit-zen").hidden=!on;el("zen").setAttribute("aria-pressed",String(on));safeStore.set("dalunwen-zen",on);
}
function applyTheme(theme){
  const value=theme==="dark"?"dark":"light";document.documentElement.dataset.theme=value;el("theme").textContent=value==="dark"?"浅色":"深色";safeStore.set("dalunwen-theme",value);
}
function setSplit(value){
  split=Math.max(25,Math.min(75,Number(value)||50));el("panes").style.setProperty("--split",split+"%");
  const handle=el("panes").querySelector(".splitter");if(handle)handle.setAttribute("aria-valuenow",String(Math.round(split)));
  safeStore.set("dalunwen-split",split);
}
function addSplitter(){
  const h=document.createElement("div");h.className="splitter";h.tabIndex=0;h.setAttribute("role","separator");h.setAttribute("aria-label","调整双栏宽度");h.setAttribute("aria-orientation","vertical");h.setAttribute("aria-valuemin","25");h.setAttribute("aria-valuemax","75");h.setAttribute("aria-valuenow",String(Math.round(split)));
  h.addEventListener("pointerdown",e=>{e.preventDefault();h.setPointerCapture(e.pointerId);document.body.classList.add("resizing");});
  h.addEventListener("pointermove",e=>{if(!h.hasPointerCapture(e.pointerId))return;const r=el("panes").getBoundingClientRect();setSplit((e.clientX-r.left)/r.width*100);});
  h.addEventListener("lostpointercapture",()=>document.body.classList.remove("resizing"));
  h.addEventListener("keydown",e=>{if(e.key==="ArrowLeft"||e.key==="ArrowRight"){e.preventDefault();setSplit(split+(e.key==="ArrowLeft"?-5:5));}});
  h.addEventListener("dblclick",()=>setSplit(50));el("panes").append(h);
}
async function attachSync(record){
  try{
    const a=record.frame.contentWindow.PDFViewerApplication;if(!a)return;await a.initializedPromise;
    const follow=(kind)=>{
      if(syncBusy||!el("sync").checked||frames.length!==2||!frames.includes(record))return;
      try{
        const other=frames.find(f=>f!==record)?.frame.contentWindow.PDFViewerApplication;
        if(!other?.pdfDocument||!a.pdfDocument)return;
        syncBusy=true;
        if(kind==="page"){const n=Math.min(a.pdfViewer.currentPageNumber,other.pdfDocument.numPages);if(other.pdfViewer.currentPageNumber!==n)other.pdfViewer.currentPageNumber=n;}
        else{const z=a.pdfViewer.currentScaleValue;if(z&&other.pdfViewer.currentScaleValue!==z)other.pdfViewer.currentScaleValue=z;}
      }catch(_){}finally{syncBusy=false;}
    };
    a.eventBus.on("pagechanging",()=>follow("page"));a.eventBus.on("scalechanging",()=>follow("zoom"));
  }catch(_){}
}
function initialize(){
const last=safeStore.get("dalunwen-last");
if(!query.has("v")&&last?.selected){selected=last.selected;if(!query.has("mode"))mode=last.mode||"auto";}
el("version-search").addEventListener("input",()=>{if(manifest)renderVersions();});
el("sidebar-toggle").addEventListener("click",()=>setSidebar(document.body.classList.contains("sidebar-hidden")));
el("zen").addEventListener("click",()=>setZen(true));el("exit-zen").addEventListener("click",()=>setZen(false));
window.addEventListener("keydown",e=>{if(e.key==="Escape"&&document.body.classList.contains("zen"))setZen(false);});
el("theme").addEventListener("click",()=>applyTheme(document.documentElement.dataset.theme==="dark"?"light":"dark"));
el("fullscreen").addEventListener("click",async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen();}catch(_){el("fullscreen").title="浏览器未允许全屏；可使用沉浸模式";}});
el("reset-split").addEventListener("click",()=>setSplit(50));
el("sync").checked=safeStore.get("dalunwen-sync")===true;
el("sync").addEventListener("change",()=>safeStore.set("dalunwen-sync",el("sync").checked));
setSplit(safeStore.get("dalunwen-split")||50);
setSidebar(matchMedia("(max-width:700px)").matches?false:safeStore.get("dalunwen-sidebar")!==false,false);
applyTheme(safeStore.get("dalunwen-theme")||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light"));
setZen(safeStore.get("dalunwen-zen")===true);
el("refresh").addEventListener("click",()=>refresh(true));
el("auto").checked=safeStore.get("dalunwen-auto")!==false;
el("auto").addEventListener("change",()=>safeStore.set("dalunwen-auto",el("auto").checked));
window.addEventListener("pagehide",savePositions);
setInterval(savePositions,3000);
setInterval(()=>{if(el("auto").checked&&!document.hidden)void refresh();},30000);
void refresh(true);
}
try{initialize();}catch(err){bootFailure(err.message||String(err));}
