/* t120: programmatic scrollTo is instant so huge pages do not stay mid-smooth-scroll
   (CSS scroll-behavior:smooth still applies to in-page hash links). */
(function(){
  var st=window.scrollTo;
  window.scrollTo=function(a,b){
    if(typeof a==='number') return st.call(window,{left:a||0,top:b||0,behavior:'auto'});
    if(a&&typeof a==='object'&&!a.behavior){
      var o={}; for(var k in a) o[k]=a[k]; o.behavior='auto';
      return st.call(window,o);
    }
    return st.call(window,a,b);
  };
})();
/* t120: hide the bottom-right dock on scroll-down; reshow on scroll-up or after 1.2s idle. */
(function(){
  var d=document, w=window;
  var dock=d.getElementById('nvdock');
  if(!dock) return;
  var launch=d.getElementById('nvlaunch');
  var lastY=w.scrollY||0;
  var idle=0;
  var ticking=false;

  function busy(){
    if(launch && launch.hasAttribute('open')) return true;
    if(d.body && d.body.classList.contains('tocopen')) return true;
    try{
      if(dock.matches(':hover, :focus-within')) return true;
    }catch(e){}
    var ae=d.activeElement;
    if(ae && dock.contains(ae)) return true;
    return false;
  }
  function show(){
    dock.classList.remove('is-away');
    dock.classList.remove('dim');
  }
  function hide(){
    if(busy()){ show(); return; }
    dock.classList.add('is-away');
  }

  w.addEventListener('scroll', function(){
    if(ticking) return;
    ticking=true;
    w.requestAnimationFrame(function(){
      ticking=false;
      var y=w.scrollY||0;
      var dy=y-lastY;
      lastY=y;
      if(busy() || y<8){ show(); }
      else if(dy>6) hide();
      else if(dy<-4) show();
      w.clearTimeout(idle);
      idle=w.setTimeout(show, 1200);
    });
  }, {passive:true});

  dock.addEventListener('focusin', show);
  dock.addEventListener('mouseenter', show);
  if(launch){
    launch.addEventListener('toggle', function(){
      if(launch.hasAttribute('open')) show();
    });
  }
})();

/* t120: do not let lazy maps/sections leave a residual scroll when the user is at the top */
(function(){
  var w=window;
  function nearTop(){return (w.scrollY||document.documentElement.scrollTop||0)<48}
  function pin(){ if(nearTop()){ try{ w.scrollTo(0,0);}catch(e){} } }
  w.addEventListener('load', function(){ requestAnimationFrame(function(){ requestAnimationFrame(pin); }); }, {once:true});
  if('ResizeObserver' in w){
    var ro=new ResizeObserver(function(){ if(nearTop()) pin(); });
    document.addEventListener('DOMContentLoaded', function(){ var m=document.getElementById('main'); if(m) ro.observe(m); }, {once:true});
  }
  if('MutationObserver' in w){
    new MutationObserver(function(){ if(nearTop()) pin(); }).observe(document.body, {attributes:true, attributeFilter:['class']});
  }
})();

/* t120: memory-map tab switcher */
(function(){
  document.querySelectorAll('.mmap').forEach(function(root){
    var on=root.querySelector('.mmap-tab.on, .mmap-tab[aria-selected="true"]');
    var key=on && on.getAttribute('data-pane');
    root.querySelectorAll('.mmap-pane').forEach(function(p){
      var show=!key || p.getAttribute('data-pane')===key;
      if(show) p.removeAttribute('hidden'); else p.setAttribute('hidden','');
      p.classList.toggle('hidden', !show);
    });
  });
  document.addEventListener('click', function(e){
    var b=e.target.closest('.mmap-tab');
    if(!b) return;
    var root=b.closest('.mmap'); if(!root) return;
    var pane=b.getAttribute('data-pane');
    root.querySelectorAll('.mmap-tab').forEach(function(x){
      var on=x===b;
      x.classList.toggle('on', on);
      x.setAttribute('aria-selected', on?'true':'false');
    });
    root.querySelectorAll('.mmap-pane').forEach(function(p){
      var show=p.getAttribute('data-pane')===pane;
      if(show) p.removeAttribute('hidden'); else p.setAttribute('hidden','');
      p.classList.toggle('hidden', !show);
    });
  });
})();

/* t120: TOC — 1/2/3/全部, filter, move current part to top, site-page list */
(function(){
  var d=document, toc=d.getElementById('toc');
  if(!toc) return;
  function $(s,r){return (r||d).querySelector(s)}
  function $$(s,r){return [].slice.call((r||d).querySelectorAll(s))}
  function hydrateT1(li){
    if(!li) return;
    var tm=li.querySelector(':scope > template.t1pack');
    if(!tm) return;
    li.appendChild(tm.content.cloneNode(true));
    tm.remove();
  }
  function setOpen(li, open){
    if(!li) return;
    if(open && li.classList.contains('t1')) hydrateT1(li);
    li.classList.toggle('closed', !open);
    var g=li.classList.contains('t1')?$('.tg',li):$('.tg2',li)||$('.tg3',li);
    if(g) g.setAttribute('aria-expanded', open?'true':'false');
  }
  function currentT1(){
    var a=$('#toc a.on');
    if(a){var t=a.closest('.t1'); if(t) return t}
    var c=$('#toc .t1.cur'); if(c) return c;
    var pg=d.body && d.body.getAttribute('data-page');
    if(pg){var x=$('#toc .t1[data-page="'+pg+'"]'); if(x) return x}
    return $('#toc .t1');
  }
  function applyLevel(lv, persist){
    $$('#toc .t1').forEach(function(li){
      if(lv==='1'){ setOpen(li, false); return; }
      hydrateT1(li);
      setOpen(li, true);
      $$('.t2.has, .t2', li).forEach(function(t2){
        var has=!!(t2.querySelector('.t3')||t2.classList.contains('has'));
        if(lv==='2'){ setOpen(t2, false); }
        else if(lv==='3'){ setOpen(t2, has||true); $$('.t3.has', t2).forEach(function(t3){ setOpen(t3,false); }); }
        else { setOpen(t2, true); $$('.t3', t2).forEach(function(t3){ setOpen(t3,true); }); }
      });
    });
    $$('.toclv [data-toclv]', toc).forEach(function(b){
      var on=b.getAttribute('data-toclv')===lv;
      b.setAttribute('aria-pressed', on?'true':'false');
      b.classList.toggle('on', on);
    });
    if(persist!==false){ try{localStorage.setItem('ui.toclv', lv)}catch(e){} }
    promote(currentT1(), false);
  }
  function promote(t1, scrollTree){
    if(!t1) return;
    var list=t1.parentElement;
    $$('#toc .t1').forEach(function(li){
      li.classList.toggle('is-focus', li===t1);
      if(li!==t1) setOpen(li, false);
    });
    hydrateT1(t1);
    setOpen(t1, true);
    if(list && list.firstElementChild!==t1){
      list.insertBefore(t1, list.firstElementChild);
    }
    if(scrollTree!==false){
      var body=$('.tocbody', toc) || toc;
      try{ body.scrollTop=0; }catch(e){}
    }
  }
  function bootChrome(){
    var head=$('.tochead', toc); if(!head) return;
    var box=$('.toclv', toc) || $('#toc .tocbtns');
    if(!box){ box=d.createElement('span'); box.className='tocbtns toclv'; head.appendChild(box); }
    box.classList.add('toclv');
    box.setAttribute('role','group');
    box.setAttribute('aria-label','目录展开到哪一级');
    box.innerHTML=
      '<button type="button" class="btn ghost tocctl" data-toclv="1" title="只显示一级标题">1级</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="2" title="展开到二级标题">2级</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="3" title="展开到三级标题">3级</button>'+
      '<button type="button" class="btn ghost tocctl" data-toclv="all" title="展开全部层级">全部</button>';
    if(!$('#tocq', toc)){
      var q=d.createElement('input');
      q.type='search'; q.id='tocq'; q.placeholder='筛选目录…'; q.setAttribute('aria-label','筛选目录');
      var after=box.nextSibling;
      if(after) head.parentNode.insertBefore(q, head.nextSibling);
      else toc.insertBefore(q, head.nextSibling);
    }
    if(!$('#toc .tocpages')){
      var pages=d.createElement('div');
      pages.className='tocpages';
      var links=$$('#ptabs a');
      if(links.length){
        pages.innerHTML='<b>全站页面 · '+links.length+' 页</b>'+
          links.map(function(a){
            var href=a.getAttribute('href')||'';
            var on=a.classList.contains('on')||a.getAttribute('aria-current')==='page'?' on':'';
            return '<a href="'+href+'" class="'+on.trim()+'">'+(a.textContent||href)+'</a>';
          }).join('');
        toc.appendChild(pages);
      }
    }
    var q=$('#tocq', toc);
    if(q && !q._t120){
      q._t120=1;
      q.addEventListener('input', function(){
        var v=(q.value||'').trim().toLowerCase();
        $$('#toc .t1').forEach(hydrateT1);
        $$('#toc .t1, #toc .t2, #toc .t3').forEach(function(li){ li.classList.remove('hidden'); });
        if(!v){ promote(currentT1(), false); return; }
        $$('#toc .t1, #toc .t2, #toc .t3').forEach(function(li){
          var a=li.querySelector(':scope > .t1r > a, :scope > a, :scope > .t2r > a, :scope > .t3r > a') || li.querySelector('a');
          var own=a && (a.textContent||'').toLowerCase().indexOf(v)>=0;
          var sub=[].some.call(li.querySelectorAll('a'), function(x){ return (x.textContent||'').toLowerCase().indexOf(v)>=0; });
          li.classList.toggle('hidden', !sub);
          if(sub) setOpen(li, true);
        });
      });
    }
    box.addEventListener('click', function(e){
      var b=e.target.closest('[data-toclv]');
      if(!b) return;
      applyLevel(b.getAttribute('data-toclv'), true);
    });
  }
  bootChrome();
  var lv='2';
  try{ var s=localStorage.getItem('ui.toclv'); if(s==='1'||s==='2'||s==='3'||s==='all') lv=s; }catch(e){}
  setTimeout(function(){
    applyLevel(lv, false);
    promote(currentT1(), true);
  }, 0);

  toc.addEventListener('click', function(e){
    var tg=e.target.closest('.tg, .tg2, .tg3');
    if(tg){
      var t1=tg.closest('.t1');
      if(t1 && tg.classList.contains('tg') && t1.querySelector(':scope > .t1r .tg')===tg){
        /* opening a top-level part: bring it to the top */
        setTimeout(function(){ if(!t1.classList.contains('closed')) promote(t1, true); }, 0);
      }
      return;
    }
    var a=e.target.closest('#toc .t1r > a');
    if(a){
      var t1=a.closest('.t1');
      if(t1) promote(t1, true);
    }
  });

  var last=null;
  var mo=new MutationObserver(function(){
    var t=currentT1();
    if(t && t!==last){ last=t; promote(t, false); }
  });
  try{ mo.observe(toc,{subtree:true,attributes:true,attributeFilter:['class']}); }catch(e){}
})();

/* t120: lazy-init heavy viz when it approaches the viewport */
(function(){
  if(!('IntersectionObserver' in window)) return;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(e){
      if(!e.isIntersecting) return;
      io.unobserve(e.target);
      e.target.classList.add('is-warm');
      var mer=e.target.querySelector('.mermaid, [data-mermaid]');
      if(mer && window.mermaid && mer.getAttribute('data-processed')!=='true'){
        try{ window.mermaid.init(undefined, mer); }catch(err){}
      }
    });
  }, {rootMargin:'600px 0px', once:true});
  document.querySelectorAll('.mapx, .mmap, figure.svg, .t90viz, .mermaid').forEach(function(x){ io.observe(x); });
})();
