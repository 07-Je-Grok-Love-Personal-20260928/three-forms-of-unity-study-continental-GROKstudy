/* t128: Reference-style grouped nav, TOC level/search controls, universal RCUV 2010 verse popup (click opens, second click closes), 5-mode topic memory map */
(function(){
  'use strict';
  var d=document, b=d.body;
  if(!b) return;

  /* === 1. Grouped Top Navigation Bar === */
  (function initTopNav(){
    var top=d.getElementById('t128-topbar');
    if(!top) return;
    var gs=[].slice.call(top.querySelectorAll('.t128-ng'));
    function place(g){
      var btn=g.querySelector('.t128-ngb'), dd=g.querySelector('.t128-ndd');
      if(!btn||!dd) return;
      var r=btn.getBoundingClientRect();
      var w=Math.min(330, innerWidth-16);
      var x=Math.max(8, Math.min(r.left, innerWidth-w-8));
      dd.style.setProperty('--ddx', x+'px');
    }
    function closeAll(except){
      gs.forEach(function(g){
        if(g!==except && g.classList.contains('open')){
          g.classList.remove('open');
          var btn=g.querySelector('.t128-ngb');
          if(btn) btn.setAttribute('aria-expanded','false');
        }
      });
    }
    gs.forEach(function(g){
      var btn=g.querySelector('.t128-ngb');
      if(!btn) return;
      btn.addEventListener('click', function(e){
        e.stopPropagation();
        if(g.classList.contains('open')){ closeAll(); }
        else { closeAll(g); place(g); g.classList.add('open'); btn.setAttribute('aria-expanded','true'); }
      });
    });
    d.addEventListener('click', function(e){
      if(!top.contains(e.target)) closeAll();
    });
    d.addEventListener('keydown', function(e){
      if(e.key==='Escape') closeAll();
    });

    /* TOC toggle button in topbar */
    var tocBtn=d.getElementById('t128-tocBtn');
    if(tocBtn){
      tocBtn.addEventListener('click', function(e){
        e.stopPropagation();
        closeAll();
        if(innerWidth<1100){ b.classList.toggle('tocopen'); }
        else { b.classList.toggle('tochide'); }
        var open=innerWidth<1100 ? b.classList.contains('tocopen') : !b.classList.contains('tochide');
        tocBtn.setAttribute('aria-expanded', open?'true':'false');
      });
    }

    /* Theme quick cycle button in topbar */
    var thBtn=d.getElementById('t128-thBtn');
    if(thBtn){
      var themes=['night','paper','warm','dim','lights','mono'];
      thBtn.addEventListener('click', function(){
        var cur=d.documentElement.getAttribute('data-theme')||'night';
        var next=themes[(themes.indexOf(cur)+1)%themes.length];
        d.documentElement.setAttribute('data-theme', next);
        try{ localStorage.setItem('tec_theme', next); localStorage.setItem('theme', next); }catch(e){}
      });
    }

    /* Smooth rAF auto-hide topbar on downward scroll, instant reveal on upward scroll */
    var lastY=scrollY, ticking=false;
    addEventListener('scroll', function(){
      if(ticking) return;
      ticking=true;
      requestAnimationFrame(function(){
        ticking=false;
        var y=scrollY;
        if(top.querySelector('.t128-ng.open')){ lastY=y; return; }
        if(y>140 && y-lastY>14){ top.classList.add('navhid'); }
        else if(lastY-y>8 || y<60){ top.classList.remove('navhid'); }
        lastY=y;
      });
    }, {passive:true});
  })();

  /* === 2. Enhanced Sidebar TOC: 1级/2级/3级/全部 + Filter === */
  (function initTocControls(){
    var toc=d.getElementById('toc');
    if(!toc) return;
    var lvBar=toc.querySelector('.t128-toclv');
    if(lvBar){
      var btns=[].slice.call(lvBar.querySelectorAll('button[data-lv]'));
      function applyLv(lv){
        btns.forEach(function(bt){ bt.setAttribute('aria-pressed', bt.getAttribute('data-lv')===String(lv)?'true':'false'); });
        var t1s=toc.querySelectorAll('.t1');
        var t2s=toc.querySelectorAll('.t2');
        if(lv===1){
          t1s.forEach(function(el){ el.classList.add('closed'); });
          t2s.forEach(function(el){ el.classList.add('closed'); });
        }else if(lv===2){
          t1s.forEach(function(el){ el.classList.remove('closed'); });
          t2s.forEach(function(el){ el.classList.add('closed'); });
        }else{
          t1s.forEach(function(el){ el.classList.remove('closed'); });
          t2s.forEach(function(el){ el.classList.remove('closed'); });
        }
      }
      btns.forEach(function(bt){
        bt.addEventListener('click', function(){ applyLv(+bt.getAttribute('data-lv')); });
      });
    }
    var q=d.getElementById('t128-tocq');
    if(q){
      q.addEventListener('input', function(){
        var v=(q.value||'').trim().toLowerCase();
        var items=toc.querySelectorAll('li');
        if(!v){
          items.forEach(function(li){ li.style.display=''; });
          return;
        }
        toc.querySelectorAll('.t1,.t2').forEach(function(el){ el.classList.remove('closed'); });
        items.forEach(function(li){
          var txt=(li.textContent||'').toLowerCase();
          li.style.display=txt.indexOf(v)>=0 ? '' : 'none';
        });
      });
    }
  })();

  /* === 3. Universal Clickable Bible Citations — RCUV 2010 (和合本修订版2010) === */
  (function initVersePopup(){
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
    var cache={}, pop=null, curEl=null;
    var me=d.currentScript || d.querySelector('script[src*="t128.js"]');
    var ver=((me&&me.src||'').match(/[?&]v=([^&]+)/)||[])[1]||'t128';

    function load(bk){
      if(!cache[bk]){
        cache[bk]=fetch('assets/data/rcuv/'+bk+'.json?v='+ver).then(function(r){
          if(!r.ok) throw 0; return r.json();
        }).catch(function(){ delete cache[bk]; return null; });
      }
      return cache[bk];
    }
    function esc(s){ return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }

    function parseList(raw){
      var s=String(raw||'').replace(/^[（(【\[]+|[）)】\]]+$/g,'').replace(/^\d+(?=[\u4e00-\u9fff])/,'').trim();
      var parts=s.split(/[;；、,，]/);
      var out=[], lastBook=null, lastChap=null;
      parts.forEach(function(p){
        p=p.replace(/\s+/g,'').replace(/：/g,':').replace(/[－—–~～]/g,'-');
        if(!p) return;
        var m0=p.match(/^([1-3]?[A-Z]{2,3})\.(\d+)(?:\.(\d+))?(?:-(?:(\d+)\.)?(\d+))?$/);
        if(m0 && BN[m0[1]]){
          lastBook=m0[1]; lastChap=+m0[2];
          var v1=m0[3]?+m0[3]:0, c2=m0[4]?+m0[4]:lastChap, v2=m0[5]?+m0[5]:v1;
          out.push({b:lastBook,c1:lastChap,v1:v1,c2:c2,v2:v2});
          return;
        }
        var m1=p.match(/^([\u4e00-\u9fff]{1,8})(\d+):(\d+)(?:-(?:(\d+):)?(\d+))?$/);
        if(m1 && ALIAS[m1[1]]){
          lastBook=ALIAS[m1[1]]; lastChap=+m1[2];
          var v1=+m1[3], c2=m1[4]?+m1[4]:lastChap, v2=m1[5]?+m1[5]:v1;
          out.push({b:lastBook,c1:lastChap,v1:v1,c2:c2,v2:v2});
          return;
        }
        var m2=p.match(/^([\u4e00-\u9fff]{1,8})(\d+)(?:-(\d+))?$/);
        if(m2 && ALIAS[m2[1]]){
          lastBook=ALIAS[m2[1]]; lastChap=+m2[2];
          var c2=m2[3]?+m2[3]:lastChap;
          out.push({b:lastBook,c1:lastChap,v1:0,c2:c2,v2:0});
          return;
        }
        if(lastBook){
          var m3=p.match(/^(\d+):(\d+)(?:-(\d+))?$/);
          if(m3){
            lastChap=+m3[1];
            out.push({b:lastBook,c1:lastChap,v1:+m3[2],c2:lastChap,v2:m3[3]?+m3[3]:+m3[2]});
            return;
          }
          var m4=p.match(/^(\d+)(?:-(\d+))?$/);
          if(m4){
            if(out.length && out[out.length-1].v1===0){
              out.push({b:lastBook,c1:+m4[1],v1:0,c2:m4[2]?+m4[2]:+m4[1],v2:0});
            }else if(lastChap){
              out.push({b:lastBook,c1:lastChap,v1:+m4[1],c2:lastChap,v2:m4[2]?+m4[2]:+m4[1]});
            }
          }
        }
      });
      return out;
    }

    function fmtTitle(r){
      var n=BN[r.b]||r.b;
      if(!r.v1) return n+' 第'+r.c1+(r.c2!==r.c1?'–'+r.c2:'')+(r.b==='PSA'?'篇':'章');
      if(r.c2!==r.c1) return n+' '+r.c1+':'+r.v1+'–'+r.c2+':'+r.v2;
      return n+' '+r.c1+':'+r.v1+(r.v2!==r.v1?'–'+r.v2:'');
    }

    function renderRef(r, data, showAll){
      if(!data || !data.v) return '<p>暂未能载入该卷经文，请稍后重试。</p>';
      var html='', count=0, cap=showAll?999:12;
      if(!r.v1){
        var ch=data.v[String(r.c1)]||{};
        var vs=Object.keys(ch).map(Number).filter(Boolean).sort(function(a,b){return a-b;});
        var limit=showAll?vs.length:Math.min(vs.length, 8);
        for(var i=0;i<limit;i++){
          html+='<span class="t128-vpv"><sup>'+vs[i]+'</sup>'+esc(ch[String(vs[i])])+'</span> ';
        }
        if(vs.length>limit){
          html+='<div style="margin-top:8px"><button type="button" class="t128-vp-more" data-expand="1">展开第 '+r.c1+' 章全部（共 '+vs.length+' 节）</button></div>';
        }
        return html || '<p>本章经文为空。</p>';
      }
      for(var c=r.c1;c<=r.c2;c++){
        var ch=data.v[String(c)]||{};
        var ks=Object.keys(ch).map(Number).filter(Boolean).sort(function(a,b){return a-b;});
        var maxV=ks.length?ks[ks.length-1]:176;
        var a=(c===r.c1)?r.v1:1;
        var e=(c===r.c2)?r.v2:maxV;
        for(var v=a;v<=e;v++){
          var tx=ch[String(v)];
          if(tx===undefined) continue;
          count++;
          if(count<=cap){
            html+='<span class="t128-vpv"><sup>'+(r.c2!==r.c1?c+':':'')+v+'</sup>'+esc(tx)+'</span> ';
          }
        }
      }
      if(!html) return '<p>和合本修订版 2010 未找到此节编号（可能因译本分节差异）。</p>';
      if(count>cap){
        html+='<div style="margin-top:8px"><button type="button" class="t128-vp-more" data-expand="1">展开全部（共 '+count+' 节）</button></div>';
      }
      return html;
    }

    function ensurePop(){
      if(pop) return pop;
      pop=d.createElement('div');
      pop.id='t128-vpop';
      pop.className='t128-vpop';
      pop.setAttribute('role','dialog');
      pop.setAttribute('aria-label','圣经经文弹窗');
      pop.hidden=true;
      pop.innerHTML='<div class="t128-vph"><div class="t128-vpt"><b id="t128-vptitle"></b><span class="t128-vpver">和合本修订版 2010</span></div><button type="button" class="t128-vpx" aria-label="关闭经文弹窗">✕</button></div><div class="t128-vpb" id="t128-vpbody"></div><div class="t128-vpf"><span>再次点击该经文引用或按 Esc 关闭</span></div>';
      pop.querySelector('.t128-vpx').addEventListener('click', closePop);
      d.body.appendChild(pop);
      return pop;
    }

    function closePop(){
      if(pop) pop.hidden=true;
      if(curEl){
        curEl.classList.remove('vp-open');
        curEl.setAttribute('aria-expanded','false');
        curEl=null;
      }
    }

    function placePop(el){
      if(!pop || innerWidth<=640) return;
      var r=el.getBoundingClientRect();
      var pw=Math.min(440, innerWidth-20);
      var ph=pop.offsetHeight || 220;
      var x=Math.max(10, Math.min(r.left, innerWidth-pw-10));
      var y=r.bottom+8;
      if(y+ph>innerHeight-10) y=Math.max(60, r.top-ph-8);
      pop.style.left=x+'px';
      pop.style.top=y+'px';
    }

    function openFor(el, refs, showAll){
      if(curEl===el && pop && !pop.hidden && !showAll){
        closePop();
        return;
      }
      if(curEl && curEl!==el){
        curEl.classList.remove('vp-open');
        curEl.setAttribute('aria-expanded','false');
      }
      curEl=el;
      el.classList.add('vp-open');
      el.setAttribute('aria-expanded','true');
      var p=ensurePop();
      var tEl=d.getElementById('t128-vptitle');
      var bEl=d.getElementById('t128-vpbody');
      tEl.textContent=refs.map(fmtTitle).join(' · ');
      bEl.innerHTML='<p style="opacity:.7">正在载入和合本修订版 2010 经文…</p>';
      p.hidden=false;
      placePop(el);

      Promise.all(refs.map(function(r){ return load(r.b); })).then(function(datas){
        if(curEl!==el) return;
        var out='';
        refs.forEach(function(r, i){
          out+='<div class="t128-vp-sec">'+(refs.length>1?'<div class="t128-vp-sh">'+esc(fmtTitle(r))+'</div>':'')+renderRef(r, datas[i], !!showAll)+'</div>';
        });
        bEl.innerHTML=out;
        var expBtn=bEl.querySelector('[data-expand="1"]');
        if(expBtn){
          expBtn.addEventListener('click', function(ev){ ev.stopPropagation(); openFor(el, refs, true); });
        }
        placePop(el);
      });
    }

    function enhanceAll(){
      var sel='.bvr, span.mk-ref, span.rf1, [data-vref], a.vref, span.vref-inline';
      [].forEach.call(d.querySelectorAll(sel), function(el){
        if(el.getAttribute('data-t128v')) return;
        var raw=el.getAttribute('data-r') || el.getAttribute('data-vref') || el.textContent;
        var refs=parseList(raw);
        if(!refs.length) return;
        el.setAttribute('data-t128v','1');
        el.classList.add('bvr');
        el.setAttribute('role','button');
        el.setAttribute('tabindex','0');
        el.setAttribute('aria-expanded','false');
        el.setAttribute('title','点击查看和合本修订版2010经文（再次点击关闭）');
        el.addEventListener('click', function(e){
          e.preventDefault();
          e.stopPropagation();
          var old=d.getElementById('vp-pop'); if(old) old.hidden=true;
          openFor(el, refs, false);
        });
        el.addEventListener('keydown', function(e){
          if(e.key==='Enter'||e.key===' '){ e.preventDefault(); openFor(el, refs, false); }
        });
      });
    }

    d.addEventListener('keydown', function(e){ if(e.key==='Escape') closePop(); });
    d.addEventListener('click', function(e){
      if(!pop || pop.hidden) return;
      if(pop.contains(e.target)) return;
      if(e.target.closest && e.target.closest('.bvr')) return;
      closePop();
    });
    if(d.readyState==='loading') d.addEventListener('DOMContentLoaded', enhanceAll);
    else enhanceAll();
    setTimeout(enhanceAll, 450);
  })();

  /* === 4. 5-Mode Topic Memory Map & Flashcards === */
  (function initTopicMM(){
    [].forEach.call(d.querySelectorAll('.t128-mm'), function(box){
      var btns=[].slice.call(box.querySelectorAll('.t128-mm-bar button[data-mode]'));
      var panes=[].slice.call(box.querySelectorAll('.t128-mm-pane[data-mode]'));
      btns.forEach(function(bt){
        bt.addEventListener('click', function(){
          var m=bt.getAttribute('data-mode');
          btns.forEach(function(x){ x.setAttribute('aria-pressed', x===bt?'true':'false'); });
          panes.forEach(function(p){ p.hidden=(p.getAttribute('data-mode')!==m); });
        });
      });
    });
    [].forEach.call(d.querySelectorAll('.t128-fc'), function(fc){
      fc.addEventListener('click', function(){ fc.classList.toggle('flipped'); });
    });
  })();
})();
