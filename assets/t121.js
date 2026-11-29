/* t121: layout is CSS; nail programmatic scroll-to-top so leftover
   smooth-scroll cannot leave the sticky ☰ over the page tools. */
(function(){
  var st=window.scrollTo;
  window.scrollTo=function(a,b){
    var r=st.apply(window, arguments);
    var top=(typeof a==='number')?b:(a&&typeof a==='object'?a.top:undefined);
    if(top===0){
      try{ document.documentElement.scrollTop=0; }catch(e){}
      try{ document.body.scrollTop=0; }catch(e){}
    }
    return r;
  };
})();
