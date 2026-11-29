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
