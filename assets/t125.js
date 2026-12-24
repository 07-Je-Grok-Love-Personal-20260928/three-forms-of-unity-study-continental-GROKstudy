/* t125: scripture popup (RCUV 2010), TOC promote for lec subpages, map fit, table cards, tap targets */
(function(){
  'use strict';
  var d=document;

  /* --- TOC: map lec-* / sot-* subpages to hub data-page --- */
  (function(){
    var body=d.body; if(!body) return;
    var pg=body.getAttribute('data-page')||'';
    var hub=null;
    if(/^lec-hc/.test(pg)) hub='lec-hc';
    else if(/^lec-dort/.test(pg)) hub='lec-dort';
    else if(/^lec-bc/.test(pg)) hub='lec-bc';
    else if(/^sot-/.test(pg)) hub='sot';
    if(hub && pg!==hub){
      body.setAttribute('data-toc-page', hub);
      /* also set data-page alias for t120 currentT1 if no exact match */
      var toc=d.getElementById('toc');
      if(toc && !toc.querySelector('.t1[data-page="'+pg+'"]')){
        var t1=toc.querySelector('.t1[data-page="'+hub+'"]');
        if(t1){ t1.classList.add('cur'); }
      }
    }
  })();

  /* Patch t120 currentT1 via data-toc-page */
  (function(){
    var orig=null;
    /* after t120 loads, enhance promote source */
    function enhance(){
      var toc=d.getElementById('toc'); if(!toc) return;
      var hub=d.body && d.body.getAttribute('data-toc-page');
      if(!hub) return;
      var t1=toc.querySelector('.t1[data-page="'+hub+'"]');
      if(!t1) return;
      /* force promote once */
      var list=t1.parentElement;
      if(list && list.firstElementChild!==t1){
        [].forEach.call(toc.querySelectorAll('.t1'), function(li){
          if(li!==t1){ li.classList.add('closed'); li.classList.remove('is-focus'); }
        });
        t1.classList.remove('closed'); t1.classList.add('is-focus','cur');
        list.insertBefore(t1, list.firstElementChild);
        try{ (toc.querySelector('.tocbody')||toc).scrollTop=0; }catch(e){}
      }
    }
    setTimeout(enhance, 50);
    setTimeout(enhance, 300);
  })();
})();

/* Scripture popup — 和合本修订版2010 (RCUV), assets/data/rcuv/<BOOK>.json */
(function(){
  'use strict';
  var d=document;
  var BN={GEN:'创世记',EXO:'出埃及记',LEV:'利未记',NUM:'民数记',DEU:'申命记',JOS:'约书亚记',JDG:'士师记',RUT:'路得记','1SA':'撒母耳记上','2SA':'撒母耳记下','1KI':'列王纪上','2KI':'列王纪下','1CH':'历代志上','2CH':'历代志下',EZR:'以斯拉记',NEH:'尼希米记',EST:'以斯帖记',JOB:'约伯记',PSA:'诗篇',PRO:'箴言',ECC:'传道书',SNG:'雅歌',ISA:'以赛亚书',JER:'耶利米书',LAM:'耶利米哀歌',EZK:'以西结书',DAN:'但以理书',HOS:'何西阿书',JOL:'约珥书',AMO:'阿摩司书',OBA:'俄巴底亚书',JON:'约拿书',MIC:'弥迦书',NAM:'那鸿书',HAB:'哈巴谷书',ZEP:'西番雅书',HAG:'哈该书',ZEC:'撒迦利亚书',MAL:'玛拉基书',MAT:'马太福音',MRK:'马可福音',LUK:'路加福音',JHN:'约翰福音',ACT:'使徒行传',ROM:'罗马书','1CO':'哥林多前书','2CO':'哥林多后书',GAL:'加拉太书',EPH:'以弗所书',PHP:'腓立比书',COL:'歌罗西书','1TH':'帖撒罗尼迦前书','2TH':'帖撒罗尼迦后书','1TI':'提摩太前书','2TI':'提摩太后书',TIT:'提多书',PHM:'腓利门书',HEB:'希伯来书',JAS:'雅各书','1PE':'彼得前书','2PE':'彼得后书','1JN':'约翰一书','2JN':'约翰二书','3JN':'约翰三书',JUD:'犹大书',REV:'启示录'};
  var ALIAS={
    '创':'GEN','创世记':'GEN','出':'EXO','出埃及记':'EXO','利':'LEV','利未记':'LEV','民':'NUM','民数记':'NUM','申':'DEU','申命记':'DEU',
    '书':'JOS','约书亚记':'JOS','士':'JDG','士师记':'JDG','得':'RUT','路得记':'RUT',
    '撒上':'1SA','撒母耳记上':'1SA','撒下':'2SA','撒母耳记下':'2SA','王上':'1KI','列王纪上':'1KI','王下':'2KI','列王纪下':'2KI',
    '代上':'1CH','历代志上':'1CH','代下':'2CH','历代志下':'2CH','拉':'EZR','以斯拉记':'EZR','尼':'NEH','尼希米记':'NEH','斯':'EST','以斯帖记':'EST',
    '伯':'JOB','约伯记':'JOB','诗':'PSA','诗篇':'PSA','箴':'PRO','箴言':'PRO','传':'ECC','传道书':'ECC','歌':'SNG','雅歌':'SNG',
    '赛':'ISA','以赛亚书':'ISA','耶':'JER','耶利米书':'JER','哀':'LAM','耶利米哀歌':'LAM','结':'EZK','以西结书':'EZK','但':'DAN','但以理书':'DAN',
    '何':'HOS','何西阿书':'HOS','珥':'JOL','约珥书':'JOL','摩':'AMO','阿摩司书':'AMO','俄':'OBA','俄巴底亚书':'OBA','拿':'JON','约拿书':'JON',
    '弥':'MIC','弥迦书':'MIC','鸿':'NAM','那鸿书':'NAM','哈':'HAB','哈巴谷书':'HAB','番':'ZEP','西番雅书':'ZEP','该':'HAG','哈该书':'HAG',
    '亚':'ZEC','撒迦利亚书':'ZEC','玛':'MAL','玛拉基书':'MAL',
    '太':'MAT','马太':'MAT','马太福音':'MAT','可':'MRK','马可':'MRK','马可福音':'MRK','路':'LUK','路加':'LUK','路加福音':'LUK',
    '约':'JHN','约翰':'JHN','约翰福音':'JHN','徒':'ACT','使徒行传':'ACT',
    '罗':'ROM','罗马书':'ROM','林前':'1CO','哥林多前书':'1CO','林后':'2CO','哥林多后书':'2CO',
    '加':'GAL','加拉太书':'GAL','弗':'EPH','以弗所书':'EPH','腓':'PHP','腓立比书':'PHP','西':'COL','歌罗西书':'COL',
    '帖前':'1TH','帖撒罗尼迦前书':'1TH','帖后':'2TH','帖撒罗尼迦后书':'2TH',
    '提前':'1TI','提摩太前书':'1TI','提后':'2TI','提摩太后书':'2TI','多':'TIT','提多书':'TIT','门':'PHM','腓利门书':'PHM',
    '来':'HEB','希伯来书':'HEB','雅':'JAS','雅各书':'JAS','彼前':'1PE','彼得前书':'1PE','彼后':'2PE','彼得后书':'2PE',
    '约壹':'1JN','约一':'1JN','约翰一书':'1JN','约翰壹书':'1JN','约贰':'2JN','约二':'2JN','约翰二书':'2JN','约翰贰书':'2JN',
    '约叁':'3JN','约三':'3JN','约翰三书':'3JN','约翰叁书':'3JN','犹':'JUD','犹大书':'JUD','启':'REV','启示录':'REV'
  };
  var cache={}, pop=null, cur=null;
  var me=d.currentScript || d.querySelector('script[src*="t125.js"]');
  var ver=((me&&me.src||'').match(/[?&]v=([^&]+)/)||[])[1]||'';

  function load(b){
    if(!cache[b]) cache[b]=fetch('assets/data/rcuv/'+b+'.json?v='+ver).then(function(r){
      if(!r.ok) throw 0; return r.json();
    }).catch(function(){ delete cache[b]; return null; });
    return cache[b];
  }
  function esc(s){ return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function parseOne(s){
    s=(s||'').replace(/\s+/g,'').replace(/：/g,':').replace(/－|—|–/g,'-');
    var m=s.match(/^([\u4e00-\u9fff]{1,8}|[1-3]?[A-Za-z]{2,4})(\d+):(\d+)(?:-(\d+))?$/);
    if(!m) return null;
    var book=ALIAS[m[1]] || (BN[m[1]]?m[1]:null);
    if(!book) return null;
    return {b:book,c1:+m[2],v1:+m[3],c2:+m[2],v2:m[4]?+m[4]:+m[3]};
  }
  function parseList(s){
    var out=[], parts=String(s||'').split(/[;；、]/);
    parts.forEach(function(p){
      p=p.replace(/^\s*\d+\.?\s*/,'').trim();
      if(!p) return;
      /* handle "约壹1:7；2:2" — second inherits book */
      var r=parseOne(p);
      if(r){ out.push(r); return; }
      if(out.length){
        var m=p.match(/^(\d+):(\d+)(?:-(\d+))?$/);
        if(m){ out.push({b:out[out.length-1].b,c1:+m[1],v1:+m[2],c2:+m[1],v2:m[3]?+m[3]:+m[2]}); }
      }
    });
    return out;
  }
  function title(r){
    var n=BN[r.b]||r.b;
    return n+' '+r.c1+':'+r.v1+(r.v2!==r.v1?'–'+r.v2:'');
  }
  function bodyHtml(r, data){
    if(!data) return '<p class="vpx">经文数据未载入。请稍后再试。</p>';
    var ch=(data.v||{})[r.c1] || (data.v||{})[String(r.c1)] || {};
    var o='', missing=0;
    for(var v=r.v1; v<=r.v2; v++){
      var t=ch[v]; if(t===undefined) t=ch[String(v)];
      if(t===undefined){ missing++; continue; }
      if(typeof t==='string' && t.charAt(0)==='='){ var hv=+t.slice(1); t=ch[hv]||ch[String(hv)]; }
      o+='<span class="vpv"><sup>'+v+'</sup>'+esc(String(t).replace(/[{}]/g,'').replace(/\(\[[^\]]*\][^)]*\)/g,'').replace(/\s+/g,' ').trim())+'</span>';
    }
    if(!o) return '<p class="vpx">本站尚未收录这段经文的修订版正文。</p>';
    if(missing) o+='<p class="vpx">（其中 '+missing+' 节暂缺）</p>';
    return o;
  }
  function close(){
    if(pop){ pop.remove(); pop=null; }
    if(cur){ cur.setAttribute('aria-expanded','false'); cur=null; }
    d.documentElement.classList.remove('vp-open');
  }
  function openFor(el, refs){
    if(cur===el && pop){ close(); return; }
    close();
    cur=el; el.setAttribute('aria-expanded','true');
    pop=d.createElement('div');
    pop.className='vp-pop'; pop.setAttribute('role','dialog'); pop.setAttribute('aria-label','经文');
    pop.innerHTML='<div class="vp-hd"><b>和合本修订版2010</b><button type="button" class="vp-x" aria-label="关闭">✕</button></div><div class="vp-bd"><p class="vpx">载入中…</p></div><div class="vp-ft"><small>点按出处再次关闭 · Esc</small></div>';
    d.body.appendChild(pop);
    d.documentElement.classList.add('vp-open');
    pop.querySelector('.vp-x').addEventListener('click', close);
    var bd=pop.querySelector('.vp-bd');
    Promise.all(refs.map(function(r){ return load(r.b).then(function(data){ return {r:r,data:data}; }); })).then(function(rows){
      bd.innerHTML=rows.map(function(x){
        return '<div class="vp-block"><h3 class="vp-t">'+esc(title(x.r))+'</h3>'+bodyHtml(x.r,x.data)+'</div>';
      }).join('');
    });
    /* position: mobile drawer / desktop near element */
    var narrow=innerWidth<720;
    if(narrow){ pop.classList.add('vp-drawer'); }
    else {
      var rect=el.getBoundingClientRect();
      pop.style.top=Math.min(rect.bottom+8, innerHeight-120)+'px';
      pop.style.left=Math.min(Math.max(8, rect.left), innerWidth-320)+'px';
    }
  }
  function refTextFrom(el){
    if(el.getAttribute('data-vref')) return el.getAttribute('data-vref');
    var t=(el.textContent||'').replace(/^\s*\d+\s*/,'').trim();
    return t;
  }
  function enhance(){
    /* .rf1 chips */
    [].forEach.call(d.querySelectorAll('span.rf1'), function(el){
      if(el.getAttribute('data-t125v')) return;
      var refs=parseList(refTextFrom(el));
      if(!refs.length) return;
      el.setAttribute('data-t125v','1');
      el.setAttribute('role','button');
      el.setAttribute('tabindex','0');
      el.setAttribute('aria-expanded','false');
      el.classList.add('vref');
      el.addEventListener('click', function(e){ e.preventDefault(); openFor(el, refs); });
      el.addEventListener('keydown', function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); openFor(el, refs);} });
    });
    /* inline [data-vref] or a.vref */
    [].forEach.call(d.querySelectorAll('[data-vref], a.vref, span.vref-inline'), function(el){
      if(el.getAttribute('data-t125v')) return;
      var refs=parseList(el.getAttribute('data-vref')||el.textContent);
      if(!refs.length) return;
      el.setAttribute('data-t125v','1');
      el.setAttribute('role','button');
      el.setAttribute('tabindex','0');
      el.classList.add('vref');
      el.addEventListener('click', function(e){ e.preventDefault(); openFor(el, refs); });
      el.addEventListener('keydown', function(e){ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); openFor(el, refs);} });
    });
  }
  d.addEventListener('keydown', function(e){ if(e.key==='Escape') close(); });
  d.addEventListener('click', function(e){
    if(!pop) return;
    if(pop.contains(e.target)) return;
    if(e.target.closest && e.target.closest('.vref, span.rf1')) return;
    close();
  });
  if(d.readyState==='loading') d.addEventListener('DOMContentLoaded', enhance);
  else enhance();
  /* re-enhance after late content */
  setTimeout(enhance, 800);
})();

/* Phone tables → stacked cards; map fit toggle */
(function(){
  var d=document;
  function stackTables(){
    if(innerWidth>700) return;
    [].forEach.call(d.querySelectorAll('main table'), function(tb){
      if(tb.closest('.vp-pop') || tb.classList.contains('no-stack')) return;
      if(tb.getAttribute('data-t125stack')) return;
      var heads=[].map.call(tb.querySelectorAll('thead th'), function(th){ return (th.textContent||'').trim(); });
      if(heads.length<2) return;
      tb.setAttribute('data-t125stack','1');
      tb.classList.add('t125-stack');
      [].forEach.call(tb.querySelectorAll('tbody tr'), function(tr){
        [].forEach.call(tr.children, function(td,i){
          if(heads[i]) td.setAttribute('data-th', heads[i]);
        });
      });
    });
  }
  function mapFit(){
    [].forEach.call(d.querySelectorAll('figure.map svg, figure.cmap svg, .map svg'), function(svg){
      if(svg.getAttribute('data-t125fit')) return;
      svg.setAttribute('data-t125fit','1');
      svg.setAttribute('preserveAspectRatio','xMidYMid meet');
      svg.style.maxWidth='100%';
      svg.style.height='auto';
      var fig=svg.closest('figure');
      if(fig && !fig.querySelector('.map-fit-tog') && innerWidth<=700){
        var btn=d.createElement('button');
        btn.type='button'; btn.className='btn ghost map-fit-tog';
        btn.textContent='全图';
        btn.setAttribute('aria-pressed','false');
        btn.addEventListener('click', function(){
          var on=fig.classList.toggle('map-zoom');
          btn.setAttribute('aria-pressed', on?'true':'false');
          btn.textContent=on?'适配':'全图';
        });
        fig.appendChild(btn);
      }
    });
    /* also ensure picture maps fill */
    [].forEach.call(d.querySelectorAll('figure.rmap img, figure.rmap svg'), function(el){
      el.style.maxWidth='100%'; el.style.height='auto';
    });
  }
  function run(){ stackTables(); mapFit(); }
  if(d.readyState==='loading') d.addEventListener('DOMContentLoaded', run); else run();
  addEventListener('resize', function(){ stackTables(); }, {passive:true});
})();

/* t125b heavy-page lazy: chunk verbatim blocks */
(function lecLazyInit(){
  function chunk(root){
    if(!root || root.dataset.lazyDone) return;
    var kids=[].slice.call(root.children);
    if(kids.length<40) { root.dataset.lazyDone='1'; return; }
    var frag=document.createDocumentFragment();
    var wrap=null; var n=0;
    kids.forEach(function(el){
      if(!wrap || n>=24){
        wrap=document.createElement('div');
        wrap.className='lec-chunk';
        frag.appendChild(wrap); n=0;
      }
      wrap.appendChild(el); n++;
    });
    root.appendChild(frag);
    root.dataset.lazyDone='1';
  }
  function run(){
    document.querySelectorAll('.lec-verbatim').forEach(chunk);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', run);
  else run();
})();
