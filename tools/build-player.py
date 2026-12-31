#!/usr/bin/env python3
"""Generate docs/player.html (web player) from channels.json.

    python3 tools/build-player.py

Standard library only. The generated page embeds the channel data, so it
works as a single static file on GitHub Pages. Playback: native HLS in
Safari, hls.js (CDN) elsewhere.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "channels.json").read_text())
embedded = json.dumps(
    {"categories": data["categories"], "channels": data["channels"]},
    ensure_ascii=False,
).replace("</", "<\\/")

PAGE = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Living TV — Web Player</title>
<style>
  :root{color-scheme:dark;--bg:#10131a;--panel:#171d29;--panel2:#1d2636;--line:#2b364d;
        --text:#eef1f7;--muted:#9aa7bd;--accent:#f0b04a;--accent2:#e8833a}
  *{box-sizing:border-box}
  body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--text)}
  header.top{position:sticky;top:0;z-index:20;background:#10131af2;backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
  .top-in{max-width:1280px;margin:0 auto;padding:14px 20px;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
  .brand{font-size:24px;font-weight:800;letter-spacing:.2px}
  .brand span{background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
  .tag{color:var(--muted);font-size:13px}
  .search{flex:1;min-width:200px}
  .search input{width:100%;background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:11px 14px;font-size:15px}
  .search input:focus{outline:2px solid var(--accent);outline-offset:1px}
  .filters{display:flex;gap:8px;overflow-x:auto;padding:10px 20px 12px;scrollbar-width:thin}
  .chip{flex:0 0 auto;background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:999px;padding:8px 13px;cursor:pointer;font-size:14px}
  .chip:hover{border-color:var(--accent)}
  .chip.active{background:var(--accent);border-color:var(--accent);color:#171204;font-weight:700}
  #catSelect{display:none;width:100%;background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:11px 12px;font-size:15px}
  @media (max-width:719px){.filters .chip{display:none}#catSelect{display:block}}
  .chip .n{opacity:.75;font-size:12px;margin-left:4px}
  main{max-width:1280px;margin:0 auto;padding:0 20px 40px}
  .stage{position:sticky;top:65px;z-index:10;background:var(--bg);padding:16px 0 8px}
  video{width:100%;max-height:58vh;background:#000;border-radius:14px;display:block;box-shadow:0 12px 40px #0009}
  .now{display:flex;align-items:center;gap:12px;margin-top:10px;flex-wrap:wrap}
  .now .title{font-size:18px;font-weight:700}
  .now .cat{color:var(--muted);font-size:14px}
  .now .spacer{flex:1}
  .favbtn{background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:999px;padding:8px 14px;cursor:pointer;font-size:14px}
  .favbtn.on{border-color:var(--accent);color:var(--accent)}
  .err{color:#ff9a9a;min-height:20px;font-size:14px}
  .hint{color:var(--muted);font-size:14px}
  section.rail{margin-top:26px}
  section.rail h2{margin:0 0 4px;font-size:19px}
  section.rail .desc{color:var(--muted);font-size:13px;margin-bottom:10px}
  .row{display:flex;gap:12px;overflow-x:auto;padding:4px 2px 12px;scrollbar-width:thin}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:12px}
  .card{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:0;cursor:pointer;text-align:left;color:var(--text);overflow:hidden;flex:0 0 168px}
  .grid .card{flex:none}
  .card:hover{border-color:var(--accent)}
  .card.active{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent) inset}
  .card img{width:100%;height:84px;object-fit:contain;background:#fff;display:block}
  .card .meta{padding:9px 11px 11px}
  .card .name{font-size:14px;font-weight:600;line-height:1.3}
  .card .cat{font-size:12px;color:var(--muted);margin-top:3px}
  .star{position:absolute;top:6px;right:6px;width:32px;height:32px;border-radius:50%;border:1px solid #0006;background:#0009;color:#fff;font-size:16px;cursor:pointer;line-height:1}
  .star.on{color:var(--accent);border-color:var(--accent)}
  footer{color:var(--muted);font-size:13px;line-height:1.6;border-top:1px solid var(--line);margin-top:36px;padding-top:16px}
  @media (max-width:640px){.stage{top:118px}video{max-height:44vh}.card{flex-basis:142px}}
</style>
</head>
<body>
<header class="top">
  <div class="top-in">
    <div>
      <div class="brand">Living <span>TV</span></div>
      <div class="tag">__COUNT__ free live channels &middot; no app, no account</div>
    </div>
    <div class="search"><input id="q" type="search" placeholder="Search channels…" aria-label="Search channels"></div>
  </div>
</header>
<main>
  <div class="filters" id="filters" role="group" aria-label="Filter by category">
    <select id="catSelect" aria-label="Filter by category"></select>
  </div>
  <div class="stage">
    <video id="v" controls playsinline></video>
    <div class="now">
      <span class="title" id="nowTitle">Pick a channel</span>
      <span class="cat" id="nowCat"></span>
      <span class="spacer"></span>
      <button class="favbtn" id="favNow" hidden>☆ Favorite</button>
    </div>
    <div class="err" id="err"></div>
    <div class="hint" id="hint">Tip: on a phone, use Share &rarr; Add to Home Screen to keep this as an app icon.</div>
  </div>
  <div id="rails"></div>
  <section class="rail" id="results" hidden>
    <h2>Search results</h2>
    <div class="grid" id="resultGrid"></div>
  </section>
  <footer>
    Unofficial community channel list &mdash; streams belong to their broadcasters and free-TV services.
    Built for English / Canada availability; some channels may be region-locked.
    A few streams are plain <code>http://</code> and browsers may block those on this secure page.
  </footer>
</main>
<script src="https://cdn.jsdelivr.net/npm/hls.js@1.5.13/dist/hls.min.js"></script>
<script>
const DATA = __DATA__;
const v=document.getElementById('v'), rails=document.getElementById('rails'),
      nowTitle=document.getElementById('nowTitle'), nowCat=document.getElementById('nowCat'),
      err=document.getElementById('err'), hint=document.getElementById('hint'),
      favNow=document.getElementById('favNow'), q=document.getElementById('q'),
      results=document.getElementById('results'), resultGrid=document.getElementById('resultGrid');
const catById=Object.fromEntries(DATA.categories.map(c=>[c.id,c]));
const store={
  get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}},
  set(k,val){try{localStorage.setItem(k,JSON.stringify(val))}catch(e){}}
};
let favs=new Set(store.get('ltv-favs',[]));
let recents=store.get('ltv-recent',[]);
let activeFilter='all';
let hls=null, current=null;

function card(ch){
  const b=document.createElement('button');b.className='card';b.dataset.url=ch.url;
  const s=document.createElement('span');s.className='star'+(favs.has(ch.url)?' on':'');s.textContent=favs.has(ch.url)?'★':'☆';
  s.setAttribute('aria-label','Favorite '+ch.name);
  s.onclick=e=>{e.stopPropagation();toggleFav(ch.url);};
  const img=document.createElement('img');img.src=ch.logo||'';img.alt='';img.loading='lazy';
  const meta=document.createElement('div');meta.className='meta';
  const name=document.createElement('div');name.className='name';name.textContent=ch.name;
  const cat=document.createElement('div');cat.className='cat';cat.textContent=(catById[ch.category]||{}).title||ch.category;
  meta.append(name,cat);b.append(s,img,meta);
  b.onclick=()=>play(ch,b);
  return b;
}
function toggleFav(url){
  favs.has(url)?favs.delete(url):favs.add(url);
  store.set('ltv-favs',[...favs]);
  document.querySelectorAll('.card').forEach(el=>{
    if(el.dataset.url===url){const st=el.querySelector('.star');st.classList.toggle('on',favs.has(url));st.textContent=favs.has(url)?'★':'☆';}
  });
  if(current&&current.url===url)syncFavNow();
  buildFilters();
  renderView();
}
function syncFavNow(){
  favNow.hidden=!current;
  favNow.classList.toggle('on',!!current&&favs.has(current.url));
  favNow.textContent=(current&&favs.has(current.url))?'★ Favorited':'☆ Favorite';
}
favNow.onclick=()=>{if(current)toggleFav(current.url);};
function play(ch,btn){
  err.textContent='';current=ch;
  document.querySelectorAll('.card.active').forEach(e=>e.classList.remove('active'));
  if(btn)btn.classList.add('active');
  nowTitle.textContent=ch.name;
  nowCat.textContent=(catById[ch.category]||{}).title||ch.category;
  syncFavNow();
  recents=[ch.url,...recents.filter(u=>u!==ch.url)].slice(0,12);
  store.set('ltv-recent',recents);
  if(hls){hls.destroy();hls=null;}
  if(v.canPlayType('application/vnd.apple.mpegurl')){v.src=ch.url;}
  else if(window.Hls&&Hls.isSupported()){
    hls=new Hls();hls.loadSource(ch.url);hls.attachMedia(v);
    hls.on(Hls.Events.ERROR,(e,d)=>{if(d.fatal)err.textContent='Could not play this stream — it may be offline or region-locked.';});
  }else{v.src=ch.url;}
  v.play().catch(()=>{err.textContent='Tap play on the video to start.';});
}
function rail(title,desc,channels){
  if(!channels.length)return null;
  const sec=document.createElement('section');sec.className='rail';
  const h=document.createElement('h2');h.textContent=title;sec.appendChild(h);
  if(desc){const d=document.createElement('div');d.className='desc';d.textContent=desc;sec.appendChild(d);}
  const row=document.createElement('div');row.className='row';
  channels.forEach(ch=>row.appendChild(card(ch)));
  sec.appendChild(row);return sec;
}
function renderRails(){
  rails.innerHTML='';
  const favCh=DATA.channels.filter(c=>favs.has(c.url));
  const r=rail('★ Favorites','Your saved channels.',favCh);if(r)rails.appendChild(r);
  const recCh=recents.map(u=>DATA.channels.find(c=>c.url===u)).filter(Boolean);
  const rr=rail('Recently played','',recCh);if(rr)rails.appendChild(rr);
  DATA.categories.forEach(c=>{
    const sec=rail(c.title,c.description,DATA.channels.filter(ch=>ch.category===c.id));
    if(sec)rails.appendChild(sec);
  });
}
function buildFilters(){
  const wrap=document.getElementById('filters');
  const sel=document.getElementById('catSelect');
  const mk=(value,label,count)=>{
    const b=document.createElement('button');b.className='chip'+(value===activeFilter?' active':'');b.dataset.filter=value;
    b.innerHTML=label+(count!=null?` <span class="n">${count}</span>`:'');
    b.onclick=()=>{activeFilter=value;buildFilters();renderView();};
    return b;
  };
  const opt=(value,label,count)=>{
    const o=document.createElement('option');o.value=value;
    o.textContent=label+(count!=null?` (${count})`:'');return o;
  };
  wrap.querySelectorAll('.chip').forEach(e=>e.remove());
  sel.innerHTML='';
  const entries=[['all','All',DATA.channels.length],['favs','★ Favorites',favs.size]]
    .concat(DATA.categories.map(c=>[c.id,c.title,DATA.channels.filter(ch=>ch.category===c.id).length]));
  entries.forEach(([v,l,n])=>{wrap.appendChild(mk(v,l,n));sel.appendChild(opt(v,l,n));});
  sel.value=activeFilter;
}
document.getElementById('catSelect').addEventListener('change',e=>{activeFilter=e.target.value;buildFilters();renderView();});
function renderView(){
  const needle=q.value.trim().toLowerCase();
  const matches=ch=>(!needle||ch.name.toLowerCase().includes(needle))
    &&(activeFilter==='all'||(activeFilter==='favs'?favs.has(ch.url):ch.category===activeFilter));
  if(activeFilter==='all'&&!needle){results.hidden=true;rails.hidden=false;renderRails();return;}
  rails.hidden=true;results.hidden=false;
  const title=activeFilter==='all'?'Search results':(activeFilter==='favs'?'★ Favorites':(catById[activeFilter]||{}).title||activeFilter);
  results.querySelector('h2').textContent=title+(needle?` — “${q.value.trim()}”`:'');
  resultGrid.innerHTML='';
  DATA.channels.filter(matches).forEach(ch=>resultGrid.appendChild(card(ch)));
  if(!resultGrid.children.length)resultGrid.innerHTML='<p class="hint">No channels match. Try a different category or search.</p>';
}
q.addEventListener('input',renderView);
buildFilters();
renderView();
</script>
</body>
</html>
'''
page = PAGE.replace("__DATA__", embedded).replace("__COUNT__", str(len(data["channels"])))
out = ROOT / "docs" / "player.html"
out.write_text(page)
print(f"wrote {out} ({len(page)} bytes, {len(data['channels'])} channels)")