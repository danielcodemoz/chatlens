'use strict';
const $=id=>document.getElementById(id), root=document.documentElement;
const originals=new Map([...document.querySelectorAll('[data-en]')].map(e=>[e,e.textContent]));
const shots={
 home:{src:'assets/home-light.webp',pt:['Visão geral','Veja as conversas, estatísticas e mensagens recentes. Exemplo fictício.'],en:['Overview','See conversations, statistics and recent messages. Fictional example, shown in Portuguese.']},
 import:{src:'assets/import-light.webp',pt:['Importação manual','Importe exportações autorizadas e escolha o formato, a ordem das datas e o fuso horário.'],en:['Manual import','Import permitted exports and choose the format, date order and time zone. Screen shown in Portuguese.']},
 search:{src:'assets/search-light.webp',pt:['Pesquisa local','Pesquise mensagens com filtros de plataforma, remetente, período e ordenação.'],en:['Local search','Search messages with platform, sender, date and sort filters. Screen shown in Portuguese.']},
 ask:{src:'assets/ask-dark-en.webp',pt:['Perguntas locais','Perguntas determinísticas com citações exactas. Interface em inglês; textos fictícios em português.'],en:['Local questions','Deterministic questions with exact citations. English interface and fictional Portuguese texts.']},
 visual:{src:'assets/visual-light.webp',pt:['Modo visual supervisionado','Leitura manual por etapas, limitada ao arquivo importado, com pausa e paragem visíveis.'],en:['Supervised visual mode','Manually stepped, read-only review of imported records with visible pause and stop controls. Screen shown in Portuguese.']},
 archive:{src:'assets/archive-light.webp',pt:['Conversas importadas','Seleccione uma conversa e reveja a proveniência SHA-256 de cada exportação.'],en:['Imported chats','Select a conversation and review the SHA-256 provenance of each export. Screen shown in Portuguese.']}
};
let lang='pt',theme='light',active='home',returnFocus=null;
function saved(key){try{return localStorage.getItem('chatlens-'+key)}catch{return null}}
function remember(key,v){try{localStorage.setItem('chatlens-'+key,v)}catch{}}
function updateHero(){
  $('heroShot').src='assets/archive-'+lang+'.webp';
  $('guide').setAttribute('aria-label',lang==='pt'?'Transferências no Edge':'Edge downloads');
}
function setTheme(next){theme=next==='dark'?'dark':'light';root.dataset.theme=theme;const label=theme==='dark'?(lang==='en'?'Switch to light theme':'Activar tema claro'):(lang==='en'?'Switch to dark theme':'Activar tema escuro');$('theme').setAttribute('aria-label',label);$('theme').title=label;$('theme').setAttribute('aria-pressed',String(theme==='dark'));document.querySelector('meta[name=theme-color]').content=theme==='dark'?'#0b1528':'#f6faf8';updateHero();if(active==="home")updateShot("home");remember('theme',theme)}
function updateShot(key,focus=false){active=key;const shot=shots[key];$('galleryShot').src=(key==='home' && theme==='dark'?'assets/home-dark.webp':shot.src)+'?v=012';$('galleryShot').alt=shot[lang].join(' — ');$('shotTitle').textContent=shot[lang][0];$('shotDesc').textContent=shot[lang][1];document.querySelectorAll('[data-shot]').forEach(b=>{const on=b.dataset.shot===key;b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;if(on&&focus)b.focus()});$('panel').setAttribute('aria-labelledby','tab-'+key)}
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
  $(show?'back':'lens').focus({preventScroll:true});
}
$('lens').onclick=()=>reveal(true);
$('back').onclick=()=>reveal(false);
$('toSearch').onclick=()=>updateShot('search');
$('context').onkeydown=e=>{if(e.key==='Escape')reveal(false)};
$('galleryImage').onclick=$('expandGallery').onclick=()=>openImage($('galleryShot'));
$('close').onclick=()=>$('lightbox').close();$('lightbox').addEventListener('click',e=>{if(e.target===$('lightbox'))$('lightbox').close()});$('lightbox').addEventListener('close',()=>{if(returnFocus instanceof HTMLElement)returnFocus.focus()});
setTheme(saved('theme')||'light');setLang(saved('lang')||'pt');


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
