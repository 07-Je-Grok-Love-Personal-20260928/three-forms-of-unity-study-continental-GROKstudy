/* Five diagram views hydrate individually; the rest stay in inert templates. */
(() => {
  function activate(tab, focus=false) {
    const map = tab.closest('.mmap');
    const key = tab.dataset.pane;
    const pane = map.querySelector('.mmap-pane[data-pane="'+key+'"]');
    if (!pane) return;
    const template = pane.querySelector(':scope > template.mmap-deferred');
    if (template) template.replaceWith(template.content);
    for (const item of map.querySelectorAll('.mmap-tab')) {
      const selected = item === tab;
      item.classList.toggle('on',selected);
      item.setAttribute('aria-selected',String(selected));
      item.tabIndex = selected ? 0 : -1;
    }
    for (const panel of map.querySelectorAll('.mmap-pane')) {
      panel.hidden = panel !== pane;
      panel.classList.remove('hidden');
    }
    if (focus) tab.focus();
  }
  for (const map of document.querySelectorAll('.mmap')) {
    const items = [...map.querySelectorAll('.mmap-tab')];
    items.forEach((item,index) => { item.tabIndex = index ? -1 : 0; });
  }
  document.addEventListener('click',event => {
    const tab = event.target.closest('.mmap-tab');
    if (tab) activate(tab);
  });
  document.addEventListener('keydown',event => {
    const tab = event.target.closest('.mmap-tab');
    const keys = ['ArrowLeft','ArrowRight','Home','End'];
    if (!tab || !keys.includes(event.key)) return;
    const tabs = [...tab.closest('.mmap').querySelectorAll('.mmap-tab')];
    const index = tabs.indexOf(tab), last = tabs.length - 1;
    const next = event.key === 'Home' ? 0 : event.key === 'End' ? last :
      (index + tabs.length + (event.key === 'ArrowRight' ? 1 : -1)) % tabs.length;
    event.preventDefault();
    activate(tabs[next],true);
  });
})();

/* Selection marks are browser-local and anchored to unchanged text. */
(() => {
  const main = document.getElementById('main');
  const dock = document.querySelector('#navc .nv-dock');
  if (!main || !dock) return;
  const page = document.body.dataset.page;
  const key = 'grokstudy.marks.v1';
  const styles = [
    ['gold','重点底纹'],['teal','经文与应许'],['line','论证实线'],
    ['dash','疑问虚线'],['ink','术语色'],['bold','加粗']
  ];
  const allowed = new Set(styles.map(([value])=>value));
  let marks = [], clip = null, stamp = 0, indexed = new Map();
  try { marks = JSON.parse(localStorage.getItem(key) || '[]'); } catch {}
  if (!Array.isArray(marks)) marks = [];
  const button = document.createElement('button');
  button.id = 'grokMarksButton';
  button.type = 'button';
  button.title = '我的阅读标记';
  button.setAttribute('aria-label',button.title);
  button.setAttribute('aria-expanded','false');
  button.innerHTML = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="m4 19 4-.8 11-11-3.2-3.2-11 11L4 19zM13.8 6l3.2 3.2M3 22h18"/></svg>';
  dock.append(button);
  const panel = document.createElement('section');
  panel.id = 'grokMarks';
  panel.hidden = true;
  panel.setAttribute('aria-labelledby','grokMarksTitle');
  panel.innerHTML = '<header><h2 id="grokMarksTitle">我的阅读标记</h2><button id="grokMarksClose" type="button" aria-label="关闭阅读标记">×</button></header><p class="mark-status" role="status">选择同一段内的文字，再点一种样式。标记保存在当前浏览器。</p><div class="mark-palette"></div><label class="mark-filter">查看 <select><option value="">全部样式</option></select></label><ol class="mark-list"></ol>';
  document.body.append(panel);
  button.setAttribute('aria-controls',panel.id);
  const msg = panel.querySelector('.mark-status');
  const palette = panel.querySelector('.mark-palette');
  const filter = panel.querySelector('select');
  const list = panel.querySelector('.mark-list');
  for (const [value,label] of styles) {
    const swatch = document.createElement('button');
    swatch.type = 'button';
    swatch.className = 'mark-'+value;
    swatch.textContent = label;
    swatch.addEventListener('pointerdown',event=>event.preventDefault());
    swatch.onclick = () => add(value);
    palette.append(swatch);
    filter.add(new Option(label,value));
  }

  function anchors() {
    const index = new Map();
    const duplicates = new Map();
    for (const element of main.querySelectorAll('p, li, dd, td')) {
      if (element.closest('.mmap,.about-page,nav,footer') || element.querySelector('p,li,dd,td')) continue;
      const text = element.textContent;
      if (text.trim().length < 4) continue;
      let hash = 2166136261;
      for (let i=0;i<text.length;i++) hash = Math.imul(hash ^ text.charCodeAt(i),16777619);
      const section = element.closest('section[id]')?.id || 'main';
      const root = section + ':' + (hash>>>0).toString(36);
      const count = duplicates.get(root) || 0;
      duplicates.set(root,count+1);
      index.set(root+':'+count,element);
      element.dataset.grokMarkAnchor = root+':'+count;
    }
    return index;
  }

  function rangeAt(block,from,to) {
    const walker = document.createTreeWalker(block,NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    let offset=0,start=false;
    for (let node=walker.nextNode();node;node=walker.nextNode()) {
      const end=offset+node.length;
      if (!start && from<end) { range.setStart(node,from-offset); start=true; }
      if (start && to<=end) { range.setEnd(node,to-offset); return range; }
      offset=end;
    }
    return null;
  }

  function paint() {
    for (const span of main.querySelectorAll('.user-mark-bold')) {
      const parent=span.parentNode;
      span.replaceWith(...span.childNodes);
      parent.normalize();
    }
    if (!indexed.size) indexed = anchors();
    const current = marks.filter(mark=>mark.page===page && allowed.has(mark.style));
    // Bold is rendered without changing any character, even when the range crosses markup.
    for (const mark of current.filter(item=>item.style==='bold')) {
      const block=indexed.get(mark.anchor);
      if (!block || block.textContent.slice(mark.from,mark.to)!==mark.quote) continue;
      const walker=document.createTreeWalker(block,NodeFilter.SHOW_TEXT);
      const segments=[];
      let offset=0;
      for (let node=walker.nextNode();node;node=walker.nextNode()) {
        const end=offset+node.length;
        const low=Math.max(0,mark.from-offset), high=Math.min(node.length,mark.to-offset);
        if (low<high && !node.parentElement.closest('.user-mark-bold')) segments.push([node,low,high]);
        offset=end;
      }
      for (const [node,low,high] of segments) {
        node.splitText(high);
        const selected=node.splitText(low);
        const span=document.createElement('strong');
        span.className='user-mark-bold';
        selected.replaceWith(span);
        span.append(selected);
      }
    }
    if (globalThis.CSS?.highlights && globalThis.Highlight) {
      for (const [style] of styles.filter(([id])=>id!=='bold')) {
        const ranges=current.filter(mark=>mark.style===style).flatMap(mark=>{
          const block=indexed.get(mark.anchor);
          const range=block && block.textContent.slice(mark.from,mark.to)===mark.quote && rangeAt(block,mark.from,mark.to);
          return range ? [range] : [];
        });
        CSS.highlights.set('grok-'+style,new Highlight(...ranges));
      }
    }
  }

  function sync() {
    try { localStorage.setItem(key,JSON.stringify(marks)); return true; }
    catch { msg.textContent='浏览器未保存这次更改。'; return false; }
  }

  function renderList() {
    list.replaceChildren();
    const current=marks.filter(mark=>mark.page===page && allowed.has(mark.style) && (!filter.value || mark.style===filter.value));
    if (!current.length) {
      const item=document.createElement('li');
      item.textContent='本页暂无这一类标记。';
      list.append(item);
    }
    for (const mark of current.slice().reverse()) {
      const item=document.createElement('li');
      const jump=document.createElement('button');
      jump.className='mark-'+mark.style;
      jump.textContent=mark.quote;
      jump.onclick=()=>{
        const block=indexed.get(mark.anchor);
        if (!block) { msg.textContent='正文已更新，暂时无法定位这条标记。'; return; }
        for (let d=block.closest('details');d;d=d.parentElement.closest('details')) d.open=true;
        toggle(false);
        block.scrollIntoView({block:'center',behavior:'instant'});
      };
      const remove=document.createElement('button');
      remove.textContent='删除';
      remove.onclick=()=>{marks=marks.filter(item=>item!==mark);sync();paint();renderList()};
      item.append(jump,remove);
      list.append(item);
    }
  }

  function add(style) {
    if (!clip) { msg.textContent='请先选择同一段内的文字。'; return; }
    const duplicate=marks.some(m=>m.page===page && m.anchor===clip.anchor && m.from===clip.from && m.to===clip.to && m.style===style);
    if (duplicate) { msg.textContent='该范围已保存同样的标记。'; return; }
    marks.push({...clip,style,page});
    if (sync()) msg.textContent='标记已保存。';
    getSelection()?.removeAllRanges();
    clip=null;
    paint();
    renderList();
  }

  function toggle(show) {
    panel.hidden=!show;
    button.setAttribute('aria-expanded',String(show));
    if (show) {
      document.getElementById('nvlaunch')?.removeAttribute('open');
      indexed=anchors();
      renderList();
    }
  }
  button.onclick=()=>toggle(panel.hidden);
  panel.querySelector('#grokMarksClose').onclick=()=>toggle(false);
  filter.onchange=renderList;
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!panel.hidden)toggle(false);});
  document.addEventListener('selectionchange',()=>{
    clearTimeout(stamp);
    stamp=setTimeout(()=>{
      const sel=getSelection();
      if (!sel || !sel.rangeCount || sel.isCollapsed) return;
      const r=sel.getRangeAt(0);
      const a=r.startContainer.parentElement?.closest('p,li,dd,td');
      const b=r.endContainer.parentElement?.closest('p,li,dd,td');
      if (!a || a!==b || !main.contains(a) || a.closest('.mmap,.about-page,nav,footer')) { clip=null; return; }
      if (!a.dataset.grokMarkAnchor) indexed=anchors();
      if (!a.dataset.grokMarkAnchor) return;
      const before=document.createRange();
      before.selectNodeContents(a);
      before.setEnd(r.startContainer,r.startOffset);
      const quote=r.toString(), from=before.toString().length;
      if (!quote.trim() || quote.length>800) { clip=null; return; }
      clip={anchor:a.dataset.grokMarkAnchor,from,to:from+quote.length,quote};
      if (!panel.hidden) msg.textContent='已选择文字，可以添加标记。';
    },95);
  });
  if (marks.some(mark=>mark.page===page)) {
    const restore=()=>{indexed=anchors();paint()};
    if ('requestIdleCallback' in window) requestIdleCallback(restore,{timeout:1000});
    else setTimeout(restore,120);
  }
})();
