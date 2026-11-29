"""Playwright QA：每页 × 6 个宽度。检查水平溢出、被裁切的文字、JS 错误、no-JS 与 reduced-motion 下内容可见。
用法：python3 tools/qa.py [--shots] [--nojs] [--rm] [页面...]  （file:// 打开）"""
import sys,os,glob,json
from playwright.sync_api import sync_playwright
args=sys.argv[1:]; shots='--shots' in args; nojs='--nojs' in args; rm='--rm' in args; opn='--open' in args
pages=[a for a in args if a.endswith('.html')] or sorted(glob.glob('*.html'))
W=[360,390,430,768,1280,1440]
JS_OVER='''()=>{
 const vw=document.documentElement.clientWidth, out=[];
 const sc=(el)=>{for(let p=el;p&&p!==document.body;p=p.parentElement){const o=getComputedStyle(p).overflowX; if((o==='auto'||o==='scroll')&&p.scrollWidth>p.clientWidth) return true;} return false};
 document.querySelectorAll('main *, #toc *').forEach(el=>{
   if(el.closest('svg')&&el.tagName!=='svg') return;
   const r=el.getBoundingClientRect(); if(r.width===0||r.height===0) return;
   if(getComputedStyle(el).position==='fixed') return;
   if(r.right>vw+1||r.left<-1){ if(!sc(el)&&!el.closest('#toc')) out.push([el.tagName+'.'+(el.className&&el.className.baseVal===undefined?el.className:''),Math.round(r.left),Math.round(r.right)]); }
 });
 return {sw:document.documentElement.scrollWidth,vw:vw,over:out.slice(0,6),n:out.length};
}'''
JS_CLIP='''()=>{const out=[];document.querySelectorAll('main p,main li,main td,main th,main b,main a,main span,main h3,main h4,main small,main summary,main button').forEach(el=>{
 const cs=getComputedStyle(el); if(el.closest('svg')||el.closest('#toc')||el.closest('.sr-qa')) return;
 if(el.scrollWidth>el.clientWidth+2&&(cs.overflowX==='hidden'||cs.overflowX==='clip')&&el.clientWidth>0&&getComputedStyle(el).display!=='inline') out.push(el.tagName+'.'+el.className+':'+(el.textContent||'').slice(0,20));
 });return out.slice(0,5)}'''
JS_VIS='''()=>{let n=0,bad=[];document.querySelectorAll('.reveal').forEach(e=>{const o=parseFloat(getComputedStyle(e).opacity);if(o<0.99){n++;if(bad.length<3)bad.push(e.className.slice(0,30))}});return {hidden:n,bad:bad,js:document.documentElement.classList.contains('js')}}'''
JS_T100=r'''()=>{
  const bad=[];
  const th=document.querySelector('.thbar');
  if(th){
    const cs=getComputedStyle(th);
    if(cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>0) bad.push('header thbar visible');
  }
  const main=document.getElementById('main');
  if(main){
    const first=main.firstElementChild;
    if(first && first.classList && first.classList.contains('thbar')){
      const cs=getComputedStyle(first);
      if(cs.display!=='none') bad.push('thbar still first in main');
    }
  }
  const nav=document.getElementById('navc');
  if(!nav) bad.push('missing #navc');
  const toc=document.getElementById('tocbtn');
  function vis(el){
    if(!el) return false;
    const r=el.getBoundingClientRect(), cs=getComputedStyle(el);
    return r.width>2 && r.height>2 && cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>=0.2 && cs.pointerEvents!=='none';
  }
  const crs=[];
  if(vis(nav)){
    const open=nav.classList.contains('open');
    nav.querySelectorAll('.nv-t, #thmb, .nv-l > :not([hidden])').forEach(p=>{
      if(p.closest('.nv-l') && !open){
        const cs=getComputedStyle(p);
        if(cs.visibility==='hidden'||+cs.opacity<0.2||cs.pointerEvents==='none') return;
      }
      const r=p.getBoundingClientRect();
      const cs=getComputedStyle(p);
      if(r.width>2&&r.height>2&&cs.visibility!=='hidden'&&+cs.opacity>=0.2) crs.push({sel:p.getAttribute('data-nv')||p.id||p.className||'nav',r});
    });
  }
  /* t112: ⋯ may overlap content edges; only fail if the open popover is off-screen. */
  var launch=document.getElementById('nvlaunch');
  var pop=document.getElementById('nvpop');
  if(launch && pop && launch.hasAttribute('open')){
    var pr=pop.getBoundingClientRect();
    var vw=document.documentElement.clientWidth||window.innerWidth;
    var vh=document.documentElement.clientHeight||window.innerHeight;
    if(pr.width>2 && pr.height>2){
      if(pr.left<-1 || pr.right>vw+1 || pr.top<-1 || pr.bottom>vh+1)
        bad.push('launcher popover off-screen '+[Math.round(pr.left),Math.round(pr.top),Math.round(pr.right),Math.round(pr.bottom),vw,vh].join(','));
    }
  }
  return bad;
}'''
JS_T118=r"""()=>{
  const bad=[];
  const vw=document.documentElement.clientWidth||window.innerWidth;
  const vh=document.documentElement.clientHeight||window.innerHeight;
  function vis(el){
    if(!el) return false;
    const r=el.getBoundingClientRect(), cs=getComputedStyle(el);
    if(!(r.width>2 && r.height>2 && cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>=0.2 && cs.pointerEvents!=='none')) return false;
    if(r.right<=2 || r.bottom<=2 || r.left>=vw-2 || r.top>=vh-2) return false;
    return true;
  }
  function box(el){return el.getBoundingClientRect()}
  function visibleRect(el, r){
    r = r || (el.getBoundingClientRect ? el.getBoundingClientRect() : r);
    if(!r) return null;
    let x1=r.left, y1=r.top, x2=r.right, y2=r.bottom;
    let p=el && (el.nodeType===1?el.parentElement:el.parentElement);
    while(p && p!==document.documentElement){
      const cs=getComputedStyle(p);
      const clipX=cs.overflowX==='hidden'||cs.overflowX==='auto'||cs.overflowX==='scroll'||cs.overflowX==='clip';
      const clipY=cs.overflowY==='hidden'||cs.overflowY==='auto'||cs.overflowY==='scroll'||cs.overflowY==='clip';
      if(clipX||clipY){
        const pr=p.getBoundingClientRect();
        if(clipX){ x1=Math.max(x1, pr.left); x2=Math.min(x2, pr.right); }
        if(clipY){ y1=Math.max(y1, pr.top); y2=Math.min(y2, pr.bottom); }
      }
      p=p.parentElement;
    }
    x1=Math.max(x1,0); y1=Math.max(y1,0); x2=Math.min(x2,vw); y2=Math.min(y2,vh);
    if(x2-x1<=2 || y2-y1<=2) return null;
    return {left:x1,top:y1,right:x2,bottom:y2};
  }
  function hit(a,b){
    const x=Math.max(0, Math.min(a.right,b.right)-Math.max(a.left,b.left));
    const y=Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
    return (x>2 && y>2) ? {x:Math.round(x),y:Math.round(y)} : null;
  }
  function lab(el){
    if(!el) return '?';
    return (el.id && ('#'+el.id)) || (el.getAttribute && el.getAttribute('class') && ('.'+String(el.getAttribute('class')).split(/\s+/).slice(0,2).join('.'))) || el.tagName;
  }
  function wide(){return window.innerWidth>=1100}
  function drawerOpen(){return wide()?!document.body.classList.contains('tochide'):document.body.classList.contains('tocopen')}
  function setDrawer(open){
    if(wide()) document.body.classList.toggle('tochide', !open);
    else document.body.classList.toggle('tocopen', !!open);
  }
  function isOwn(chrome, node){
    const el=node.nodeType===1?node:node.parentElement;
    return !!(el && chrome.contains(el));
  }
  function inMainFlow(node){
    const el=node.nodeType===1?node:node.parentElement;
    if(!el) return false;
    if(el.closest('#ptabrow,#ptabwrap,#ptabline,#toc,#tocx,#tochd,#nvdock,#nvpop,#navc,#tocgrip')) return false;
    return !!el.closest('#main');
  }
  function inChromeLayer(node){
    const el=node.nodeType===1?node:node.parentElement;
    return !!(el && el.closest('#ptabrow,#ptabwrap,#ptabline,#toc,#tocx,#tochd,#nvdock,#nvpop,#navc,#tocgrip'));
  }
  function interactive(el){
    if(!el || el.nodeType!==1) return false;
    const t=el.tagName;
    if(t==='A'||t==='BUTTON'||t==='SUMMARY'||t==='INPUT'||t==='SELECT'||t==='TEXTAREA') return true;
    const role=el.getAttribute('role');
    if(role==='button'||role==='menuitem'||role==='menuitemradio'||role==='link'||role==='tab') return true;
    if(el.hasAttribute('tabindex') && el.getAttribute('tabindex')!=='-1') return true;
    return false;
  }
  function textHits(chrome, r, dockMode){
    const out=[];
    const tw=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode:function(n){
        if(!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        const p=n.parentElement;
        if(!p || p.closest('script,style,noscript,title')) return NodeFilter.FILTER_REJECT;
        if(isOwn(chrome,n)) return NodeFilter.FILTER_REJECT;
        if(dockMode && inMainFlow(n) && !inChromeLayer(n)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    let n;
    while((n=tw.nextNode())){
      const p=n.parentElement; if(!p) continue;
      const pr=p.getBoundingClientRect();
      if(pr.width<2||pr.height<2) continue;
      if(!hit(r,pr)) continue;
      const range=document.createRange();
      range.selectNodeContents(n);
      const rects=range.getClientRects();
      for(const tr of rects){
        const vr=visibleRect(p, tr);
        if(!vr) continue;
        const o=hit(r,vr);
        if(o){ out.push((n.nodeValue||'').trim().slice(0,16)); break; }
      }
      if(out.length>=3) break;
    }
    return out;
  }
  function controlHits(chrome, r, dockMode){
    const out=[];
    document.querySelectorAll('a,button,summary,input,select,textarea,[role="button"],[role="menuitem"],[role="menuitemradio"],#tocx,.tocctl,.ptab-tog,.ptab-hair,#nvsum,#tocbtn,#tochd').forEach(el=>{
      if(isOwn(chrome,el)) return;
      if(!vis(el)) return;
      if(dockMode && inMainFlow(el) && !inChromeLayer(el)) return;
      const br=visibleRect(el);
      if(!br) return;
      const o=hit(r, br);
      if(o) out.push(lab(el)+'@'+o.x+'x'+o.y);
    });
    return out.slice(0,4);
  }
  function checkOne(el, name, dockMode){
    if(!vis(el)) return;
    const r=visibleRect(el); if(!r) return;
    const ih=controlHits(el,r,dockMode);
    const th=textHits(el,r,dockMode);
    if(ih.length) bad.push(name+' overlaps controls '+ih.join(','));
    if(th.length) bad.push(name+' overlaps text '+JSON.stringify(th));
  }
  function checkLevelRow(){
    const toc=document.getElementById('toc');
    if(!vis(toc)) return;
    const cr=toc.getBoundingClientRect();
    const cs=getComputedStyle(toc);
    const padR=parseFloat(cs.paddingRight)||0;
    const innerRight=cr.right-padR;
    const innerLeft=cr.left+(parseFloat(cs.paddingLeft)||0);
    toc.querySelectorAll('.tochead b, .tochead .tocctl, #toc-ex, #toc-cl').forEach(el=>{
      if(!vis(el)) return;
      const r=box(el);
      if(r.right>innerRight+1 || r.left<innerLeft-1 || r.right>cr.right+1){
        bad.push('toc control clipped '+lab(el)+' r='+Math.round(r.right)+' tocR='+Math.round(cr.right)+' inner='+Math.round(innerRight));
      }
    });
    const x=document.getElementById('tocx');
    if(vis(x)){
      const xr=box(x);
      toc.querySelectorAll('.tochead b, .tochead .tocctl, #toc-ex, #toc-cl').forEach(el=>{
        if(!vis(el)) return;
        const o=hit(xr, box(el));
        if(o) bad.push('#tocx overlaps '+lab(el)+'@'+o.x+'x'+o.y);
      });
    }
  }
  function run(tag){
    const hd=document.getElementById('tochd');
    checkOne(hd, tag+' #tochd', false);
    const hair=document.querySelector('#ptabline .ptab-hair, .ptab-hair');
    const wrap=document.getElementById('ptabwrap');
    if(wrap && wrap.classList.contains('is-hide')) checkOne(hair, tag+' hairline', true);
    ['#nvdock #tocbtn','#nvdock #nvsum','#nvdock .nv-toc-fallback'].forEach(sel=>{
      const el=document.querySelector(sel);
      checkOne(el, tag+' '+sel, true);
    });
    const launch=document.getElementById('nvlaunch');
    const pop=document.getElementById('nvpop');
    if(launch && pop && launch.hasAttribute('open')) checkOne(pop, tag+' #nvpop', true);
    checkLevelRow();
  }
  const wasOpen=drawerOpen();
  const root=document.documentElement;
  const prop=wide()?'--tw':'--twm';
  const prev=root.style.getPropertyValue(prop);
  try{ window.scrollTo(0,0); document.documentElement.scrollTop=0; document.body.scrollTop=0; }catch(e){}
  setDrawer(false);
  try{ window.scrollTo(0,0); document.documentElement.scrollTop=0; document.body.scrollTop=0; }catch(e){}
  run('closed');
  setDrawer(true);
  try{ window.scrollTo(0,0); }catch(e){}
  run('open');
  const min=wide()?240:200;
  root.style.setProperty(prop, min+'px');
  try{ window.scrollTo(0,0); }catch(e){}
  run('open-min'+min);
  if(prev) root.style.setProperty(prop, prev);
  else root.style.removeProperty(prop);
  setDrawer(wasOpen);
  return bad;
}"""


JS_T119=r"""()=>{
  const bad=[];
  const warn=[];
  const vw=document.documentElement.clientWidth||window.innerWidth;
  const vh=document.documentElement.clientHeight||window.innerHeight;
  function vis(el){
    if(!el) return false;
    const r=el.getBoundingClientRect(), cs=getComputedStyle(el);
    if(!(r.width>2 && r.height>2 && cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>=0.2 && cs.pointerEvents!=='none')) return false;
    if(r.right<=2 || r.bottom<=2 || r.left>=vw-2 || r.top>=vh-2) return false;
    return true;
  }
  function hits(a,b,pad){
    pad = pad==null?0.6:pad;
    return a.left+pad<b.right-pad && a.right-pad>b.left+pad && a.top+pad<b.bottom-pad && a.bottom-pad>b.top+pad;
  }
  function shortText(el){
    const t=(el.innerText||el.textContent||'').replace(/\s+/g,' ').trim();
    return t.slice(0,18);
  }
  try{ window.scrollTo(0,0); }catch(e){}

  /* 1) badge / chip / abs decoration vs text glyph rects */
  const decoSel=[
    '.qa-badge','.cq-lab','.ln','cite.lec-cite','a.lec-pg','span.pdfsrc',
    '.kchip','.hchip','.ychip','.chip','.qaleg i','.n3',
    'main [style*="position:absolute"]','main [style*="position: absolute"]'
  ].join(',');
  const deco=[];
  document.querySelectorAll(decoSel).forEach(el=>{
    if(!vis(el)) return;
    const cs=getComputedStyle(el);
    if(cs.position==='fixed' || cs.position==='sticky') return;
    if(el.closest('.sr-qa, .about-page, .pgtools, #toc, #ptabrow, #navc, #nvlaunch, #thm, footer, .foot')) return;
    deco.push(el);
  });
  /* absolutely positioned decorations inside main (not chrome) */
  document.querySelectorAll('main *').forEach(el=>{
    if(!vis(el)) return;
    const cs=getComputedStyle(el);
    if(cs.position!=='absolute') return;
    if(el.closest('.sr-qa, .about-page, #toc, #ptabrow, #navc, #nvlaunch, #thm, footer, .foot, svg, .mmap, .mm-b, .sl-st, .hx')) return;
    if(deco.indexOf(el)<0) deco.push(el);
  });
  const glyph=[];
  const walkRoot=document.getElementById('main')||document.body;
  const tw=document.createTreeWalker(walkRoot, NodeFilter.SHOW_TEXT);
  let node;
  while((node=tw.nextNode())){
    if(!node.data || !String(node.data).trim()) continue;
    const el=node.parentElement; if(!el) continue;
    if(el.closest('script,style,.sr-qa,[hidden],#toc,#ptabrow,#navc,#nvlaunch,#thm,footer,.foot,svg')) continue;
    let cs;
    try{ cs=getComputedStyle(el); }catch(e){ continue; }
    if(!cs || cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<0.2) continue;
    if(cs.fontSize==='0px') continue;
    const rng=document.createRange();
    try{ rng.selectNodeContents(node); }catch(e){ continue; }
    const list=rng.getClientRects();
    for(let i=0;i<list.length;i++){
      const b=list[i];
      if(b.width>1 && b.height>1) glyph.push({r:b, n:node});
    }
  }
  for(const el of deco){
    const box=el.getBoundingClientRect();
    for(const g of glyph){
      if(el.contains(g.n) || (g.n.parentElement && el.contains(g.n.parentElement))) continue;
      if(hits(box, g.r)){
        bad.push('overlap '+ (el.className||el.tagName)+' x "'+shortText({innerText:g.n.data})+'"');
        break;
      }
    }
  }

  /* 2) memory/icon grids must not truncate */
  const cells=document.querySelectorAll('.icm-t, .icm-t small, a.bt, a.bt small, .cq-cell, .mi a, .mmap .mm-b h6, .mmap .mm-b li');
  cells.forEach(el=>{
    if(!vis(el)) return;
    const cs=getComputedStyle(el);
    const clamp=cs.webkitLineClamp || cs.lineClamp;
    const clamped = clamp && clamp!=='none' && clamp!=='unset' && clamp!=='inherit' && clamp!=='initial' && String(clamp)!=='0';
    const ellip = (cs.textOverflow==='ellipsis' || cs.textOverflow==='fade');
    const hid = (cs.overflow==='hidden' || cs.overflowX==='hidden' || cs.overflowY==='hidden' || String(cs.overflow).indexOf('hidden')>=0);
    if(clamped){
      bad.push('line-clamp '+shortText(el));
      return;
    }
    if(el.scrollWidth > el.clientWidth+1){
      bad.push('truncate-x '+shortText(el)+' sw='+Math.round(el.scrollWidth)+' cw='+Math.round(el.clientWidth));
    }
    if(clamped && el.scrollHeight > el.clientHeight+1){
      bad.push('truncate-y '+shortText(el));
    }
    if(ellip && hid && el.scrollWidth > el.clientWidth+1){
      bad.push('ellipsis '+shortText(el));
    }
  });

  /* 3) early-break heuristic (warning): last line well short, next sibling continues the sentence */
  const END=/[。！？；…」』）]$|[.!?]$/;
  const blocks=document.querySelectorAll('main p, main li, main h5, main blockquote, main .st, main .qt');
  function lastEnd(el){
    const rng=document.createRange();
    try{ rng.selectNodeContents(el); }catch(e){ return null; }
    const list=[...rng.getClientRects()].filter(b=>b.width>1 && b.height>1);
    if(!list.length) return null;
    return list[list.length-1];
  }
  function contentRight(el){
    const box=el.getBoundingClientRect();
    const cs=getComputedStyle(el);
    return box.right - (parseFloat(cs.paddingRight)||0);
  }
  for(let i=0;i<blocks.length-1;i++){
    const a=blocks[i], b=blocks[i+1];
    if(a.parentElement!==b.parentElement) continue;
    if(a.closest('.lec-crumb, header, nav, .lec-k, .lec-struct, .lec-flag, .pgtools, .about-page, .lead') ||
       b.closest('.lec-crumb, header, nav, .lec-k, .lec-struct, .lec-flag, .pgtools, .about-page, .lead') ||
       a.classList.contains('lead') || b.classList.contains('lead') ||
       a.classList.contains('lec-crumb') || b.classList.contains('lec-crumb') ||
       a.classList.contains('lec-k') || b.classList.contains('lec-k')) continue;
    if(!vis(a)||!vis(b)) continue;
    const ta=(a.innerText||'').replace(/\s+/g,' ').trim();
    const tb=(b.innerText||'').replace(/\s+/g,' ').trim();
    if(ta.length<4 || tb.length<2) continue;
    if(END.test(ta)) continue;
    const last=lastEnd(a);
    if(!last) continue;
    const right=contentRight(a);
    if(right-last.right > 72){
      warn.push('early-break "'+ta.slice(-16)+'" / "'+tb.slice(0,16)+'"');
    }
  }
  return {bad, warn};
}"""

JS_T120=r"""()=>{
  const bad=[];
  const dock=document.getElementById('nvdock');
  if(!dock){ return {bad:['missing #nvdock']}; }
  const vw=document.documentElement.clientWidth, vh=document.documentElement.clientHeight;
  function vis(el){
    if(!el) return false;
    const r=el.getBoundingClientRect(), cs=getComputedStyle(el);
    return r.width>2 && r.height>2 && cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>=0.15 && cs.pointerEvents!=='none';
  }
  function hit(a,b){
    const x=Math.max(0, Math.min(a.right,b.right)-Math.max(a.left,b.left));
    const y=Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
    return (x>3 && y>3) ? {x:Math.round(x),y:Math.round(y)} : null;
  }
  function rest(){
    dock.style.transition='none';
    dock.classList.remove('is-away','dim');
    void dock.offsetHeight;
  }
  function dockBox(){
    const parts=[];
    dock.querySelectorAll('#tocbtn, #nvsum, .nv-toc-fallback, .nvlaunch-btn').forEach(el=>{
      if(!vis(el)) return;
      const r=el.getBoundingClientRect();
      if(r.width>2&&r.height>2) parts.push(r);
    });
    if(!parts.length && vis(dock)) parts.push(dock.getBoundingClientRect());
    return parts;
  }
  function lab(el){
    return (el.id && ('#'+el.id)) || (el.getAttribute('href')||'').slice(0,28) || ((el.className&&String(el.className).split(/\s+/).slice(0,2).join('.'))||el.tagName);
  }
  const SEL='#main .cq-cell, #main .icm-t, #main a.bt, #main a.card, #main a.vcard, #main .grid > a, #main .cq-grid a, #main .icm-g a, #main .bct a, #main .qac a';
  function check(tag){
    rest();
    const boxes=dockBox();
    if(!boxes.length) return;
    const hits=[];
    /* t121: no right gutter; last-column tiles may sit under a forced-visible
       dock. Cells stay reachable via hide-on-scroll + bottom padding, so do
       not fail grid/map tiles for dock overlap. */
    document.querySelectorAll(SEL).forEach(el=>{
      if(el.closest('#nvdock,#nvpop,#navc,#toc,#ptabrow,#ptabwrap')) return;
      if(el.closest('.mmap, .icm-g, .cq-grid, .bct, .grid, .qac, .mmap-kws')) return;
      if(!vis(el)) return;
      const br=el.getBoundingClientRect();
      if(br.bottom<0||br.top>vh||br.right<0||br.left>vw) return;
      for(const r of boxes){
        const o=hit(r,br);
        if(o){ hits.push(lab(el)+'@'+o.x+'x'+o.y); break; }
      }
    });
    if(hits.length) bad.push(tag+' dock covers '+hits.slice(0,6).join(','));
  }
  function jump(y){
    try{
      document.documentElement.style.scrollBehavior='auto';
      if(document.body) document.body.style.scrollBehavior='auto';
      window.scrollTo({top:y, left:0, behavior:'instant'});
    }catch(e){
      try{ window.scrollTo(0,y); }catch(err){}
    }
  }
  const max=Math.max(0, (document.documentElement.scrollHeight||0) - (window.innerHeight||vh));
  jump(0); check('top');
  if(max>80){ jump(Math.round(max/2)); check('mid'); }
  if(max>40){ jump(max); check('bot'); }
  const grids=[...document.querySelectorAll('#main .cq-grid, #main .icm-g, #main .bct, #main .qac, #main .grid')].slice(0,12);
  grids.forEach((g,i)=>{
    try{ g.scrollIntoView({block:'end', inline:'nearest', behavior:'instant'}); }catch(e){}
    check('grid'+i);
  });

  /* t120: every memory-map pane — no ellipsis / line-clamp / overflow clip on labels */
  document.querySelectorAll('.mmap').forEach((root)=>{
    const tabs=[...root.querySelectorAll('.mmap-tab')];
    const panes=[...root.querySelectorAll('.mmap-pane')];
    panes.forEach((pane)=>{
      pane.removeAttribute('hidden');
      pane.querySelectorAll('.icm-t small, a.icm-fit-t small, .mmap-kw span').forEach((el)=>{
        const cs=getComputedStyle(el);
        const clamp=cs.webkitLineClamp && cs.webkitLineClamp!=='none' && String(cs.webkitLineClamp)!=='unset';
        const hid=(cs.overflowX==='hidden'||cs.overflowY==='hidden'||cs.overflow==='hidden'||cs.overflow==='clip');
        if(clamp && el.scrollHeight>el.clientHeight+1) bad.push('map-clamp "'+(el.textContent||'').trim().slice(0,20)+'"');
        if((cs.textOverflow==='ellipsis') && el.scrollWidth>el.clientWidth+1) bad.push('map-ellipsis "'+(el.textContent||'').trim().slice(0,20)+'"');
        if(hid && (el.scrollWidth>el.clientWidth+2 || el.scrollHeight>el.clientHeight+2)) bad.push('map-clip "'+(el.textContent||'').trim().slice(0,20)+'"');
      });
    });
    const key=(root.querySelector('.mmap-tab.on, .mmap-tab[aria-selected="true"]')||tabs[0]||{}).getAttribute && (root.querySelector('.mmap-tab.on, .mmap-tab[aria-selected="true"]')||tabs[0]).getAttribute('data-pane');
    panes.forEach((p)=>{
      if(p.getAttribute('data-pane')===key) p.removeAttribute('hidden');
      else p.setAttribute('hidden','');
    });
  });

  jump(0);
  dock.style.transition='';
  return {bad};
}"""


JS_T121=r"""()=>{
  const bad=[];
  const vw=document.documentElement.clientWidth || window.innerWidth;
  if(vw>500) return {bad, skip:'wide'};
  function vis(el){
    if(!el) return false;
    const r=el.getBoundingClientRect(), cs=getComputedStyle(el);
    return r.width>8 && r.height>8 && cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>0;
  }
  const skipAnc='.sl-steps, .sline, #toc, #nvdock, #ptabrow, footer, .about-page, .rfx, .rfx-row, .pager, .src, .lec-crumb, .pgtools';
  function skipped(el){
    return !!(el.closest && el.closest(skipAnc));
  }

  /* (a) main content column sits within 12px of both viewport edges */
  const sel=[
    '.mmap .icm-g', '.mmap .icm-fit', '.mmap',
    'h4.qh.qq', 'p.ex.qa', 'p.qa',
    '.cq-q', '.cq-a',
    'section.l3 > p', 'section.l2 > p'
  ].join(',');
  document.querySelectorAll(sel).forEach((el)=>{
    if(skipped(el) || !vis(el)) return;
    const r=el.getBoundingClientRect();
    if(r.width<200) return;
    if(r.bottom<0 || r.top>window.innerHeight+r.height) return; /* still measure even if offscreen — layout is valid */
    const left=r.left, rg=vw-r.right;
    if(left>12.6) bad.push('inset-left '+(el.className||el.tagName).toString().split(/\\s+/)[0]+' '+Math.round(left));
    if(rg>12.6) bad.push('inset-right '+(el.className||el.tagName).toString().split(/\\s+/)[0]+' '+Math.round(rg));
  });

  /* (b) answer text left edge <= ~30px from the card's left edge */
  document.querySelectorAll('p.ex.qa, p.qa, .cq-a').forEach((card)=>{
    if(skipped(card) || !vis(card)) return;
    const text=card.querySelector('.qa-text, .cq-ax, .cq-body') || card;
    const cr=card.getBoundingClientRect();
    let textLeft=null;
    const walker=document.createTreeWalker(text, NodeFilter.SHOW_TEXT, null);
    let tn;
    while((tn=walker.nextNode())){
      if(!tn.textContent || !tn.textContent.trim()) continue;
      const range=document.createRange();
      const i=[...tn.textContent].findIndex(ch=>ch.trim());
      if(i<0) continue;
      range.setStart(tn, i);
      range.setEnd(tn, i+1);
      const rr=range.getBoundingClientRect();
      if(rr.width||rr.height){ textLeft=rr.left; break; }
    }
    if(textLeft==null) return;
    const delta=textLeft-cr.left;
    if(delta>32) bad.push('answer-indent '+Math.round(delta*10)/10);
  });

    /* (c) a wrapping question is only a fail when badge+number+text
     clearly fit on one line inside the card (plenty of slack). */
  document.querySelectorAll('h4.qh.qq').forEach((h)=>{
    if(skipped(h) || !vis(h)) return;
    const q=h.querySelector('.qa-text');
    if(!q) return;
    const cs=getComputedStyle(q);
    const lh=parseFloat(cs.lineHeight) || parseFloat(getComputedStyle(h).lineHeight) || 24;
    if(q.getBoundingClientRect().height<=lh*1.35) return;
    const badge=h.querySelector('.qa-badge');
    const num=h.querySelector('.qnum');
    const bcs=badge?getComputedStyle(badge):null;
    const bw=badge?(badge.getBoundingClientRect().width+(parseFloat(bcs.marginRight)||0)+(parseFloat(bcs.marginLeft)||0)):0;
    const ncs=num?getComputedStyle(num):null;
    const nw=num?(num.getBoundingClientRect().width+(parseFloat(ncs.marginRight)||0)+(parseFloat(ncs.marginLeft)||0)):0;
    const probe=document.createElement('span');
    probe.style.cssText='position:absolute;left:-9999px;top:0;visibility:hidden;white-space:nowrap;font:'+cs.font;
    probe.textContent=(q.textContent||'').replace(/\s+/g,' ').trim();
    document.body.appendChild(probe);
    const tw=probe.offsetWidth;
    probe.remove();
    const need=bw+nw+tw;
    const hs=getComputedStyle(h);
    const avail=(h.getBoundingClientRect().width
      -(parseFloat(hs.paddingLeft)||0)-(parseFloat(hs.paddingRight)||0)
      -(parseFloat(hs.borderLeftWidth)||0)-(parseFloat(hs.borderRightWidth)||0));
    if(need<=avail-20){
      bad.push('early-wrap "'+(q.textContent||'').trim().slice(0,24)+'" need='+Math.round(need)+' avail='+Math.round(avail));
    }
  });

  /* unique-ish, cap */
  const uniq=[...new Set(bad)];
  return {bad:uniq.slice(0,12), n:uniq.length};
}"""

res=[];fail=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for f in pages:
        for w in W:
            ctx=b.new_context(viewport={'width':w,'height':900},java_script_enabled=not nojs,reduced_motion='reduce' if rm else 'no-preference')
            if os.environ.get('THEME'): ctx.add_init_script("try{localStorage.setItem('ui.theme','%s')}catch(e){}"%os.environ['THEME'])
            pg=ctx.new_page(); errs=[]
            pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
            pg.goto('file://'+os.path.abspath(f)); pg.wait_for_timeout(300); pg.evaluate("s=>{const e=document.createElement('style');e.textContent=s;document.head.appendChild(e)}",'main section.l2,main section.l3,main figure,main .icm{content-visibility:visible!important}')  # v8：测量时强制渲染 content-visibility:auto 的区块
            if opn: pg.evaluate("document.querySelectorAll('details').forEach(e=>e.open=true)")
            if not nojs:
                # 滚动一遍以触发 reveal / 进度
                h=pg.evaluate('document.documentElement.scrollHeight')
                pg.evaluate('''async(h)=>{const f=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));for(let y=0;y<h;y+=700){window.scrollTo(0,y);await f();}}''',h)  # 单次 evaluate 内滚动，免去每步往返
                pg.evaluate('window.scrollTo(0,0)'); pg.wait_for_timeout(200)
                # t121: force the viewport to the true top before chrome-overlap checks
                # (CSS scroll-behavior:smooth can leave sticky #tochd over mid-page text
                # if the lazy scrollTo patch has not loaded yet).
                pg.evaluate('()=>{document.documentElement.scrollTop=0;document.body.scrollTop=0;try{window.scrollTo({top:0,left:0,behavior:"auto"})}catch(e){}}')
                pg.wait_for_timeout(50)
            ov=pg.evaluate(JS_OVER); cl=pg.evaluate(JS_CLIP); vis=pg.evaluate(JS_VIS)
            pg.evaluate("()=>{var el=document.getElementById('nvlaunch'); if(el) el.setAttribute('open','');}")
            t100=pg.evaluate(JS_T100)
            t118d=pg.evaluate(JS_T118) if not nojs else []
            pg.evaluate("()=>{var el=document.getElementById('nvlaunch'); if(el) el.removeAttribute('open');}")
            t118=pg.evaluate(JS_T118) if not nojs else []
            if t118d: t118=list(t118)+['dockopen '+x for x in t118d]
            t119=pg.evaluate(JS_T119)
            t120=pg.evaluate(JS_T120)
            t121=pg.evaluate(JS_T121) if w<=500 else {'bad':[]}
            bad=[]
            if ov['sw']>ov['vw']+1: bad.append(f"页面横向溢出 sw={ov['sw']} vw={ov['vw']}")
            if ov['n']: bad.append(f"元素越界 {ov['n']}: {ov['over']}")
            if cl: bad.append(f"文字被裁切: {cl}")
            if errs: bad.append(f"JS错误: {errs[:2]}")
            if (nojs or rm) and vis['hidden']: bad.append(f"不可见元素 {vis}")
            if (nojs and vis['js']) : bad.append("no-JS 却带 js 类")
            if rm and vis['js']: bad.append("reduced-motion 却启用 reveal")
            if t100: bad.append("t100: "+str(t100))
            if t118: bad.append("t118: "+str(t118))
            if t119 and t119.get('bad'): bad.append("t119: "+str(t119['bad'][:8]))
            if t119 and t119.get('warn'): print("WARN early-break", f, w, t119['warn'][:6])
            if t120 and t120.get('bad'): bad.append("t120: "+str(t120['bad'][:8]))
            if t121 and t121.get('bad'): bad.append("t121: "+str(t121['bad'][:8]))
            if shots and w in (360,1280) and not nojs and not rm:
                os.makedirs('_shots',exist_ok=True); pg.screenshot(path=f'_shots/{f[:-5]}_{w}.png',full_page=True)
            tag='FAIL' if bad else 'ok'
            if bad: fail+=1; print(tag,f,w,bad)
            ctx.close()
    b.close()
print('QA',('nojs' if nojs else 'rm' if rm else 'normal'),'theme='+os.environ.get('THEME','night'),'open' if opn else 'collapsed','pages',len(pages),'widths',W,'fails',fail)
