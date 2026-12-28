/* t129: restore 深夜星空 default + historical palettes, portal top-nav dropdowns, restore 2-dot dock */
(function(){
  'use strict';
  var d=document, de=d.documentElement;
  var THEMES={
    starry:'#070d22', graphite:'#0f1011', inkjade:'#0b1110', dawn:'#f7f1e6', jade:'#03201e',
    grape:'#140a26', sakura:'#fbf1f4', ocean:'#031a2e', amber:'#1c1108', cloud:'#f4f5f7',
    eye:'#e6f0df', navy:'#0a1020', court:'#f3ead8', celadon:'#e8f0ea', wisteria:'#efeaf4',
    charcoal:'#161314', lights:'#000000', dim:'#15202b', paper:'#f0f2f5', warm:'#fbfbfa', mono:'#ffffff'
  };
  var KEY='ui.theme';
  var FLAG='ui.theme.t129';

  function stored(){
    try{ return localStorage.getItem(KEY); }catch(e){ return null; }
  }
  function migrated(t){
    var flag=null;
    try{ flag=localStorage.getItem(FLAG); }catch(e){}
    if(!flag){
      if(!t || t==='night') t='starry';
      try{ localStorage.setItem(FLAG,'1'); if(t) localStorage.setItem(KEY,t); }catch(e){}
    }
    if(!t || t==='night') t='starry';
    if(!THEMES[t]) t='starry';
    return t;
  }
  function mark(t){
    [].forEach.call(d.querySelectorAll('[data-theme-set]'), function(b){
      b.setAttribute('aria-checked', b.getAttribute('data-theme-set')===t ? 'true' : 'false');
    });
  }
  function apply(t, save){
    t=migrated(t);
    if(t==='starry') de.setAttribute('data-theme','starry');
    else de.setAttribute('data-theme', t);
    var m=d.querySelector('meta[name="theme-color"]');
    if(m) m.setAttribute('content', THEMES[t]||THEMES.starry);
    if(save){ try{ localStorage.setItem(KEY,t); localStorage.setItem(FLAG,'1'); }catch(e){} }
    mark(t);
    return t;
  }
  apply(stored(), false);

  function bindThemes(){
    var box=d.getElementById('thm'), btn=d.getElementById('thmb');
    [].forEach.call(d.querySelectorAll('[data-theme-set]'), function(b){
      if(b.getAttribute('data-t129')==='1') return;
      b.setAttribute('data-t129','1');
      b.addEventListener('click', function(e){
        e.preventDefault();
        e.stopPropagation();
        apply(b.getAttribute('data-theme-set'), true);
        if(box){ box.classList.remove('open'); }
        if(btn){ btn.setAttribute('aria-expanded','false'); }
      });
    });
    mark(migrated(stored()));
  }

  function openThemeMenu(){
    var launch=d.getElementById('nvlaunch');
    var box=d.getElementById('thm');
    var btn=d.getElementById('thmb');
    if(launch) launch.open=true;
    if(box) box.classList.add('open');
    if(btn) btn.setAttribute('aria-expanded','true');
  }

  function portalDropdowns(){
    var top=d.getElementById('t128-topbar');
    if(!top || top.getAttribute('data-t129')==='1') return;
    top.setAttribute('data-t129','1');
    var groups=[].slice.call(top.querySelectorAll('.t128-ng'));
    groups.forEach(function(g){
      var dd=g.querySelector('.t128-ndd');
      if(!dd) return;
      dd._t129g=g;
      d.body.appendChild(dd);
    });
    function dds(){ return [].slice.call(d.querySelectorAll('body > .t128-ndd')); }
    function place(g, dd){
      var btn=g.querySelector('.t128-ngb');
      if(!btn) return;
      var r=btn.getBoundingClientRect();
      var w=Math.min(330, innerWidth-16);
      var x=Math.max(8, Math.min(r.left, innerWidth-w-8));
      dd.style.left=x+'px';
      dd.style.top='54px';
      dd.style.width=w+'px';
      dd.style.setProperty('--ddx', x+'px');
    }
    function closeAll(except){
      groups.forEach(function(g){
        if(g===except) return;
        g.classList.remove('open');
        var btn=g.querySelector('.t128-ngb');
        if(btn) btn.setAttribute('aria-expanded','false');
      });
      dds().forEach(function(dd){
        if(except && dd._t129g===except) return;
        dd.classList.remove('t129-open');
      });
    }
    function openGroup(g){
      var dd=dds().filter(function(x){ return x._t129g===g; })[0];
      if(!dd) return;
      closeAll(g);
      place(g, dd);
      g.classList.add('open');
      dd.classList.add('t129-open');
      var btn=g.querySelector('.t128-ngb');
      if(btn) btn.setAttribute('aria-expanded','true');
    }
    groups.forEach(function(g){
      var btn=g.querySelector('.t128-ngb');
      if(!btn) return;
      var fresh=btn.cloneNode(true);
      btn.parentNode.replaceChild(fresh, btn);
      fresh.addEventListener('click', function(e){
        e.preventDefault();
        e.stopPropagation();
        if(g.classList.contains('open')) closeAll();
        else openGroup(g);
      });
    });
    d.addEventListener('click', function(e){
      var t=e.target;
      if(t.closest && (t.closest('#t128-topbar') || t.closest('body > .t128-ndd'))) return;
      closeAll();
    });
    d.addEventListener('keydown', function(e){ if(e.key==='Escape') closeAll(); });
    addEventListener('resize', function(){
      groups.forEach(function(g){
        if(!g.classList.contains('open')) return;
        var dd=dds().filter(function(x){ return x._t129g===g; })[0];
        if(dd) place(g, dd);
      });
    });
    var nav=top.querySelector('.t128-nav');
    if(nav) nav.addEventListener('scroll', function(){
      groups.forEach(function(g){
        if(!g.classList.contains('open')) return;
        var dd=dds().filter(function(x){ return x._t129g===g; })[0];
        if(dd) place(g, dd);
      });
    }, {passive:true});
  }

  function bindTopTheme(){
    var th=d.getElementById('t128-thBtn');
    if(!th || th.getAttribute('data-t129')==='1') return;
    var fresh=th.cloneNode(true);
    th.parentNode.replaceChild(fresh, th);
    fresh.setAttribute('data-t129','1');
    fresh.setAttribute('title','选择主题配色');
    fresh.setAttribute('aria-label','选择主题配色');
    fresh.setAttribute('aria-haspopup','true');
    fresh.addEventListener('click', function(e){
      e.preventDefault();
      e.stopPropagation();
      openThemeMenu();
    });
  }

  function boot(){
    apply(stored(), false);
    bindThemes();
    portalDropdowns();
    bindTopTheme();
  }
  if(d.readyState==='loading') d.addEventListener('DOMContentLoaded', boot);
  else boot();
  addEventListener('load', function(){ apply(stored(), false); bindThemes(); });
  setTimeout(function(){ apply(stored(), false); bindThemes(); }, 800);
})();
