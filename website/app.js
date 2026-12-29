'use strict';
const $=id=>document.getElementById(id), root=document.documentElement;
const originals=new Map([...document.querySelectorAll('[data-en]')].map(e=>[e,e.textContent]));
const shots={
 tour:{pt:['Demonstração','Pesquisa por palavra e perguntas sobre o arquivo. Conversa fictícia.'],en:['Demo','Keyword search and questions about the archive. Fictional conversation.']},
 home:{src:'assets/home-light.webp',pt:['Visão geral','Veja as conversas, estatísticas e mensagens recentes. Exemplo fictício.'],en:['Overview','See conversations, statistics and recent messages. Fictional example, shown in Portuguese.']},
 import:{src:'assets/import-light.webp',pt:['Importação manual','Importe exportações autorizadas e escolha o formato, a ordem das datas e o fuso horário.'],en:['Manual import','Import permitted exports and choose the format, date order and time zone. Screen shown in Portuguese.']},
 search:{src:'assets/search-light.webp',pt:['Pesquisa local','Pesquise mensagens com filtros de plataforma, remetente, período e ordenação.'],en:['Local search','Search messages with platform, sender, date and sort filters. Screen shown in Portuguese.']},
 ask:{src:'assets/ask-dark-en.webp',pt:['Perguntas locais','Perguntas determinísticas com citações exactas. Interface em inglês; textos fictícios em português.'],en:['Local questions','Deterministic questions with exact citations. English interface and fictional Portuguese texts.']},
 visual:{src:'assets/visual-light.webp',pt:['Modo visual supervisionado','Leitura manual por etapas, limitada ao arquivo importado, com pausa e paragem visíveis.'],en:['Supervised visual mode','Manually stepped, read-only review of imported records with visible pause and stop controls. Screen shown in Portuguese.']},
 archive:{src:'assets/archive-light.webp',pt:['Conversas importadas','Seleccione uma conversa e reveja a proveniência SHA-256 de cada exportação.'],en:['Imported chats','Select a conversation and review the SHA-256 provenance of each export. Screen shown in Portuguese.']}
};
let lang='pt',theme='light',active='tour',returnFocus=null;
function saved(key){try{return localStorage.getItem('chatlens-'+key)}catch{return null}}
function remember(key,v){try{localStorage.setItem('chatlens-'+key,v)}catch{}}
function updateHero(){
  $('heroShot').src='assets/archive-'+lang+'.webp';
  const noteSrc='assets/motion/message-'+lang+'.webp';
  if(part('.note').getAttribute('src')!==noteSrc){
    model.querySelectorAll('.note').forEach(el=>el.src=noteSrc);
    prepareLayers();
  }
  labelMotion();
  $('guide').setAttribute('aria-label',lang==='pt'?'Transferências no Edge':'Edge downloads');
}
function setTheme(next){theme=next==='dark'?'dark':'light';root.dataset.theme=theme;const label=theme==='dark'?(lang==='en'?'Switch to light theme':'Activar tema claro'):(lang==='en'?'Switch to dark theme':'Activar tema escuro');$('theme').setAttribute('aria-label',label);$('theme').title=label;$('theme').setAttribute('aria-pressed',String(theme==='dark'));document.querySelector('meta[name=theme-color]').content=theme==='dark'?'#0b1528':'#f6faf8';updateHero();if(active==="home")updateShot("home");remember('theme',theme)}
function updateShot(key,focus=false){active=key;const shot=shots[key];const demo=key==='tour';
  $('movie').hidden=!demo;
  $('galleryImage').hidden=demo;
  $('expandGallery').hidden=demo;
  syncVideo();
  if(!demo)$('galleryShot').src=(key==='home' && theme==='dark'?'assets/home-dark.webp':shot.src)+'?v=012';$('galleryShot').alt=shot[lang].join(' — ');$('shotTitle').textContent=shot[lang][0];$('shotDesc').textContent=shot[lang][1];document.querySelectorAll('[data-shot]').forEach(b=>{const on=b.dataset.shot===key;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;if(on&&focus)b.focus()});$('panel').setAttribute('aria-labelledby','tab-'+key)}
function menuLabel(){const open=$('menu').getAttribute('aria-expanded')==='true';$('menu').setAttribute('aria-label',lang==='en'?(open?'Close menu':'Open menu'):(open?'Fechar menu':'Abrir menu'))}
function closeMenu(){$('navlinks').classList.remove('open');$('menu').setAttribute('aria-expanded','false');menuLabel()}
function setLang(next){lang=next==='en'?'en':'pt';root.lang=lang==='en'?'en':'pt-MZ';originals.forEach((v,e)=>{e.textContent=lang==='en'?e.dataset.en:v});$('pt').setAttribute('aria-pressed',String(lang==='pt'));$('en').setAttribute('aria-pressed',String(lang==='en'));document.title=lang==='en'?'ChatLens · Conversations in context':'ChatLens · Conversas com contexto';document.querySelector('meta[name=description]').content=lang==='en'?'ChatLens — local conversation archive and evidence workspace. 100% Open Source (MIT License).':'ChatLens — arquivo local de conversas e estúdio de evidências. 100% Open Source (Licença MIT).';document.querySelector('.nav').setAttribute('aria-label',lang==='en'?'Main navigation':'Navegação principal');document.querySelector('.languages').setAttribute('aria-label',lang==='en'?'Language':'Idioma');document.querySelector('.signal').setAttribute('aria-label',lang==='en'?'Product principles':'Princípios');$('tabs').setAttribute('aria-label',lang==='en'?'Application screenshots':'Capturas da aplicação');[$('galleryImage')].forEach(e=>e.setAttribute('aria-label',lang==='en'?'Enlarge screenshot':'Ampliar captura'));$('lightbox').setAttribute('aria-label',lang==='en'?'Enlarged screenshot':'Captura ampliada');$('close').setAttribute('aria-label',lang==='en'?'Close screenshot':'Fechar captura');menuLabel();updateShot(active);setTheme(theme);remember('lang',lang)}
function openImage(img){returnFocus=document.activeElement;$('largeShot').src=img.src;$('largeShot').alt=img.alt;$('lightbox').showModal();$('close').focus()}
$('pt').onclick=()=>setLang('pt');$('en').onclick=()=>setLang('en');$('theme').onclick=()=>setTheme(theme==='dark'?'light':'dark');
$('menu').onclick=()=>{const open=$('menu').getAttribute('aria-expanded')!=='true';$('menu').setAttribute('aria-expanded',String(open));$('navlinks').classList.toggle('open',open);menuLabel()};
$('navlinks').querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()});
document.querySelectorAll('[data-shot]').forEach(b=>{b.onclick=()=>updateShot(b.dataset.shot);b.addEventListener('keydown',e=>{const keys=Object.keys(shots),i=keys.indexOf(active);let n;if(e.key==='ArrowRight')n=(i+1)%keys.length;else if(e.key==='ArrowLeft')n=(i+keys.length-1)%keys.length;else if(e.key==='Home')n=0;else if(e.key==='End')n=keys.length-1;else return;e.preventDefault();updateShot(keys[n],true)})});
function reveal(show) {
  $('lens').setAttribute('aria-expanded', String(show));
  $('lens').hidden=show;
  $('context').hidden=!show;
  labelMotion(); syncMotion();
  $(show?'back':'lens').focus({preventScroll:true});
}
$('lens').onclick=()=>reveal(true);
$('back').onclick=()=>reveal(false);
$('toSearch').onclick=()=>updateShot('search');
$('context').onkeydown=e=>{if(e.key==='Escape')reveal(false)};
$('galleryImage').onclick=$('expandGallery').onclick=()=>openImage($('galleryShot'));
$('close').onclick=()=>$('lightbox').close();$('lightbox').addEventListener('click',e=>{if(e.target===$('lightbox'))$('lightbox').close()});$('lightbox').addEventListener('close',()=>{if(returnFocus instanceof HTMLElement)returnFocus.focus()});



const setup=$('setup'), guide=$('guide');
document.querySelectorAll('[data-setup]').forEach(link=>{
  link.addEventListener('click',event=>{
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    // The browser follows the attachment link in the original user gesture.
    // No synthetic second download, redirect timer or automatic installation.
    if (!setup.open) setup.showModal();
    guide.src='assets/edge-'+lang+'.mp4';
    guide.muted=true;
    if(!matchMedia('(prefers-reduced-motion: reduce)').matches)
      guide.play().catch(()=>{ /* native controls remain available */ });
  });
});
setup.addEventListener('submit',()=>guide.pause());
setup.addEventListener('cancel',()=>guide.pause());
setup.addEventListener('close',()=>{
  if(setup.open)return;
  guide.pause();
  guide.removeAttribute('src');
  guide.load();
});
setup.addEventListener('click',e=>{
  const box=setup.getBoundingClientRect();
  if(e.target===setup && (e.clientX<box.left||e.clientX>box.right||e.clientY<box.top||e.clientY>box.bottom))setup.close();
});

function showSupport(){
  closeMenu();
  if(!$('supportPanel').open)$('supportPanel').showModal();
}
document.querySelectorAll('a[href="https://danielpro.dev/apoiar/"]:not(#supportPanel a)').forEach(link=>{
  link.addEventListener('click',event=>{
    if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
    event.preventDefault();
    showSupport();
  });
});
function fromDesktop(){if(location.hash==='#apoiar')showSupport()}
window.addEventListener('hashchange',fromDesktop);
fromDesktop();

const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const translate=(pt,en)=>lang==='pt'?pt:en;
const hero=$('lens'), model=$('model'), pauseHero=$('stopMotion');
const part=selector=>model.querySelector(selector);
const rig={root:part('.assembly'),cards:part('.cards'),beads:part('.beads'),
  note:part('.assembly > .note'),rim:part('.rim'),glass:part('.glass'),magnified:part('.glass img'),reply:part('.reply'),
  wa:part('.wa'),tg:part('.tg'),dots:model.querySelectorAll('.reply i')};
let generation=0;
let motionPaused=reduced.matches, onHero=false, ready=false, raf=0, stamp=0, played=0;
function labelMotion(){
  pauseHero.hidden=!ready||hero.hidden;
  pauseHero.textContent=motionPaused?'▶':'Ⅱ';
  pauseHero.title=motionPaused?translate('Reproduzir animação','Play animation'):translate('Pausar animação','Pause animation');
  pauseHero.setAttribute('aria-label',pauseHero.title);
}
// A closed 9 s path. All offsets are fractions of the original Blender frame.
const path=[[0,0,0,0],[.11,0,0,0],[.26,-10.5,-3,12],[.34,-10.5,-3,12],
  [.49,0,0,0],[.56,0,0,0],[.71,9,-4,11],[.79,9,-4,11],[.94,0,0,0],[1,0,0,0]];
function pose(u){
  const tau=Math.PI*2, theta=u*tau, wave=Math.sin(theta), bob=Math.sin(2*theta);
  let end=1;
  while(end<path.length-1&&path[end][0]<u)end++;
  const a=path[end-1],b=path[end],t=(1-Math.cos(Math.PI*(u-a[0])/(b[0]-a[0])))/2;
  const at=i=>a[i]+(b[i]-a[i])*t;
  const x=at(1), y=at(2)+bob*.7, angle=at(3);
  rig.root.style.transform='translateY('+(-wave*1.6)+'%) rotate('+bob*.55+'deg)';
  rig.cards.style.transform='translateY('+(-bob*1.55)+'%) rotate('+wave*3+'deg)';
  rig.reply.style.transform='translateY('+(bob*2.4)+'%) rotate('+wave*3.5+'deg)';
  rig.beads.style.transform='translate('+(1.1*bob)+'%,'+(wave*3)+'%)';
  rig.dots.forEach((el,i)=>{const lift=Math.pow(Math.max(0,Math.sin(4*theta-i*.78)),4);
    el.style.transform='translateY('+(-lift*38)+'%) scale('+(1+.12*lift)+')'});
  // The matching card follows the search just enough to keep the word legible.
  const drift='translate('+(x*.64)+'%,'+(y*.36)+'%)';
  rig.note.style.transform=drift;
  rig.rim.style.transform='translate('+x+'%,'+y+'%) rotate('+angle+'deg)';
  const axis=(45.4+x)+'% '+(40.6+y)+'%';
  rig.glass.style.clipPath='ellipse(14.9% 17.2% at '+axis+')';
  rig.magnified.style.transformOrigin=axis;
  rig.magnified.style.transform='scale('+(1.09+.035*Math.cos(2*theta))+') '+drift;
  rig.glass.style.setProperty('--glint',(50+44*wave)+'%');
  // Each export source advances as the magnifier passes its card.
  const wa=Math.max(0,-x/10.5),tg=Math.max(0,x/9);
  rig.wa.style.transform='translate('+(-wa*12)+'%,'+(-wave*16)+'%) rotateY('+(16-wa*17)+'deg) rotate('+(-10+wa*13)+'deg) scale('+(.87+wa*.3)+')';
  rig.tg.style.transform='translate('+(tg*13)+'%,'+(wave*19)+'%) rotateY('+(-19+tg*20)+'deg) rotate('+(8-tg*15)+'deg) scale('+(.87+tg*.3)+')';
}
function tick(now){
  if(stamp) played+=Math.min(80,now-stamp);
  stamp=now;
  pose((played%9000)/9000);
  raf=requestAnimationFrame(tick);
}
function syncMotion(){
  cancelAnimationFrame(raf);
  stamp=0;
  if(ready&&onHero&&!motionPaused&&!document.hidden&&!hero.hidden&&!document.querySelector('dialog[open]'))
    raf=requestAnimationFrame(tick);
}
pauseHero.onclick=()=>{motionPaused=!motionPaused;labelMotion();syncMotion()};
function prepareLayers(){
  const id=++generation;
  Promise.all([...model.querySelectorAll('img')].map(el=>el.decode())).then(()=>{
  if(id!==generation)return;
  ready=true;pose((played%9000)/9000);hero.classList.add('ready');labelMotion();syncMotion()
}).catch(()=>{if(id!==generation)return;ready=false;hero.classList.remove('ready');labelMotion();syncMotion()});
}

const film=$('tour'), movie=$('movie'), toggle=$('toggleTour'), seek=$('seek'), full=$('fullTour');
let inView=false, paused=reduced.matches, blocked=false;
const clock=seconds=>Math.floor(seconds/60)+':'+String(Math.floor(seconds%60)).padStart(2,'0');
function updateControls(){
  toggle.textContent=film.paused?'▶':'Ⅱ';
  toggle.title=film.paused?translate('Reproduzir vídeo','Play video'):translate('Pausar vídeo','Pause video');
  toggle.setAttribute('aria-label',toggle.title);
  seek.setAttribute('aria-label',translate('Posição do vídeo','Video position'));
  const expanded=!!document.fullscreenElement;
  full.title=expanded?translate('Sair do ecrã inteiro','Exit fullscreen'):translate('Ecrã inteiro','Fullscreen');
  full.setAttribute('aria-label',full.title);
  film.setAttribute('aria-label',translate('Demonstração do ChatLens','ChatLens demonstration'));
  const time=film.currentTime;
  const k=time<1.46||time>=20.8?0:time<3.82?1:time<12.12?2:3;
  $('phase').textContent=translate(['Início','Conversas','Pesquisa','Perguntar'][k],['Home','Chats','Search','Ask'][k]);
  $('elapsed').textContent=clock(time);
  if(Number.isFinite(film.duration)&&film.duration){
    seek.value=Math.round(1000*time/film.duration);
    seek.setAttribute('aria-valuetext',clock(time)+' / '+clock(film.duration));
  }
}
function syncVideo(){
  const visible=(inView||document.fullscreenElement===movie)&&!document.hidden&&active==='tour'&&!document.querySelector('dialog[open]');
  const play=visible&&!paused&&!blocked;
  film.autoplay=play;
  if(!play)film.pause();
  const src='assets/tour-'+lang+'.mp4';
  if(film.getAttribute('src')!==src&&(visible||film.hasAttribute('src'))){
    film.muted=true;film.src=src;blocked=false;
  }
  if(play&&film.paused)film.play().catch(err=>{
    if(err.name==='NotAllowedError'){blocked=true;updateControls()}
  });
  updateControls();
}
function switchPlay(){paused=!film.paused;blocked=false;syncVideo()}
toggle.onclick=film.onclick=switchPlay;
seek.oninput=()=>{if(Number.isFinite(film.duration))film.currentTime=film.duration*Number(seek.value)/1000};
full.onclick=async()=>{
  if(document.fullscreenElement)await document.exitFullscreen();
  else if(movie.requestFullscreen)await movie.requestFullscreen();
  else if(film.webkitEnterFullscreen)film.webkitEnterFullscreen();
};
full.hidden=!movie.requestFullscreen&&!film.webkitEnterFullscreen;
for(const event of ['timeupdate','play','pause','loadedmetadata'])film.addEventListener(event,updateControls);
film.addEventListener('error',()=>{if(active==='tour')updateShot('home')});
function refresh(){syncVideo();syncMotion()}
document.addEventListener('fullscreenchange',refresh);
document.addEventListener('visibilitychange',refresh);
reduced.addEventListener('change',()=>{paused=motionPaused=reduced.matches;labelMotion();refresh()});
const dialogs=new MutationObserver(refresh);
document.querySelectorAll('dialog').forEach(el=>dialogs.observe(el,{attributes:true,attributeFilter:['open']}));
const observer=new IntersectionObserver(entries=>{
  entries.forEach(item=>{
    if(item.target===hero)onHero=item.isIntersecting;
    if(item.target===movie)inView=item.isIntersecting;
  });
  refresh();
});
observer.observe(hero);observer.observe(movie);
setTheme(saved('theme')||'light');setLang(saved('lang')||'pt');prepareLayers();
