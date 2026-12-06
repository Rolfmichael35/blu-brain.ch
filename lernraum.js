/* BLU BRAIN KI-Academy · ki-101 · Videos + persönlicher Lernraum
   Fortschritt nur im Browser (localStorage), keine Anmeldung, kein Server-Speicher, kein Tracking. */
(function(){
const D=JSON.parse(document.getElementById('lernraum-daten').textContent);
const P='bb_ki101_lr_';
const S={get(k,d){try{const v=JSON.parse(localStorage.getItem(P+k));return v==null?d:v}catch(e){return d}},set(k,v){try{localStorage.setItem(P+k,JSON.stringify(v))}catch(e){}}};
const q=s=>document.querySelector(s);
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const HINW='KI-Avatar, Figur und Stimme KI-generiert, keine reale Person.';

/* ---------- Videos ---------- */
function videoHTML(k,danach){const v=D.videos[k];if(!v)return'';
 return '<figure class="vid" data-k="'+k+'"><div class="vbox"><video controls preload="metadata" playsinline crossorigin="anonymous"'+(poster(v.mp4)?' poster="'+poster(v.mp4)+'"':'')+'>'+
 '<source src="'+v.mp4+'" type="video/mp4"><track kind="subtitles" srclang="de" label="Deutsch" src="'+v.vtt+'" default></video></div>'+
 '<figcaption><strong>'+esc(v.wer)+'</strong> · '+HINW+'</figcaption>'+
 (danach?'<p class="danach">'+esc(danach)+'</p>':'')+'</figure>'}
/* Vorschaubild = erstes Bild des Videos (Cloudinary so_0), kein #t= in der Adresse */
function poster(u){return /\/video\/upload\//.test(u||'')?u.replace('/video/upload/','/video/upload/so_0/').replace(/\.mp4(\?.*)?$/,'.jpg'):''}
/* Videos beginnen immer bei 0:00 (auch nach Zurück-Navigation); Fortsetzen nur, wenn der Nutzer selbst spult */
function startBeiNull(vid){vid.addEventListener('loadedmetadata',()=>{if(vid.paused&&vid.currentTime>0)vid.currentTime=0},{once:true});
 if(vid.readyState>0&&vid.paused&&vid.currentTime>0)vid.currentTime=0}
window.addEventListener('pageshow',e=>{if(e.persisted)document.querySelectorAll('video').forEach(v=>{if(v.paused)v.currentTime=0})});
function fallback(fig){const k=fig.dataset.k,v=D.videos[k];
 fig.querySelector('.vbox').innerHTML='<div class="vph"><div class="vph-in"><span class="ava">'+(k==='v0'?'T':'L')+'</span><div><strong>Video folgt in Kürze</strong><br><span class="muted">'+esc(v.wer)+' · '+esc(v.titel)+'</span></div></div>'+
 '<details><summary>Text zum Video lesen</summary><p>'+esc(v.skript||'')+'</p></details></div>'}
function wireVideos(root){root.querySelectorAll('figure.vid').forEach(fig=>{const s=fig.querySelector('source');if(!s)return;
 s.addEventListener('error',()=>fallback(fig));const vid=fig.querySelector('video');vid.addEventListener('error',()=>fallback(fig));startBeiNull(vid);
 if(location.protocol!=='http:'&&location.protocol!=='https:')fallback(fig)})}
function setzeLektionsVideos(){document.querySelectorAll('.vslot').forEach(el=>{const k=el.dataset.v;
 el.innerHTML=videoHTML(k,k==='5'?'Bitte lesen Sie jetzt den Text zum Abschnitt und machen Sie danach die Transferaufgabe und den Test.':'Bitte lesen Sie jetzt den Text zum Abschnitt.')});wireVideos(document)}
function willkommen(force){const box=q('#willkommen');if(!box)return;if(S.get('begruesst',false)&&!force){box.hidden=true;return}
 box.innerHTML='<h2>Willkommen in der KI-Academy</h2>'+videoHTML('v0')+'<button class="btn" id="losgehts">Los geht\'s mit Lektion 1</button>';box.hidden=false;wireVideos(box);
 q('#losgehts').onclick=()=>{S.set('begruesst',true);const v=box.querySelector('video');if(v)v.pause();box.hidden=true;q('#a2')&&q('#a2').scrollIntoView({behavior:'smooth'})}}

/* ---------- Punkte, Serie ---------- */
const tag=d=>{const x=d||new Date();return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')};
const tagNr=s=>Math.floor(Date.UTC(+s.slice(0,4),+s.slice(5,7)-1,+s.slice(8,10))/864e5);
const ABZ=[3,7,14,30];
function punkte(){const tf=S.get('tf',{p:0}),b=S.get('blitz',{}),sp=S.get('spiel',{best:0});
 return (tf.p||0)+Object.values(b).reduce((a,x)=>a+x*2,0)+(sp.best||0)}
function kopf(){const tf=S.get('tf',{serie:0,last:null});let serie=tf.serie||0;if(tf.last&&tagNr(tag())-tagNr(tf.last)>1)serie=0;
 q('#lr-punkte').textContent=punkte();q('#lr-serie').textContent=serie+(serie===1?' Tag':' Tage');
 q('#lr-abz').innerHTML=ABZ.map(n=>'<span class="abz'+((tf.max||0)>=n?' an':'')+'" title="'+n+' Tage am Stück">'+n+'</span>').join('')}

/* ---------- Tagesfrage ---------- */
function tagesfrage(){const box=q('#lr-tf'),heute=tag(),i=((tagNr(heute)%D.tagesfragen.length)+D.tagesfragen.length)%D.tagesfragen.length,f=D.tagesfragen[i];
 const tf=S.get('tf',{p:0,serie:0,max:0,last:null,antw:null});
 let h='<p class="frage">'+esc(f.f)+'</p>';
 if(tf.last===heute&&tf.antw){const ok=tf.antw.ok;h+='<p class="'+(ok?'ok':'bad')+'"><strong>'+(ok?'Richtig. +10 Punkte':'Leider falsch. +3 Punkte fürs Mitmachen')+'</strong></p><p>'+esc(f.e)+'</p><p class="muted">Die nächste Frage kommt morgen.</p>';box.innerHTML=h;return}
 h+='<div class="rf"><button class="btn" data-a="1">Richtig</button><button class="btn" data-a="0">Falsch</button></div>';box.innerHTML=h;
 box.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{const ok=(b.dataset.a==='1')===f.r;
  const d=tf.last?tagNr(heute)-tagNr(tf.last):99;tf.serie=d===1?(tf.serie||0)+1:1;tf.max=Math.max(tf.max||0,tf.serie);
  tf.p=(tf.p||0)+(ok?10:3);tf.last=heute;tf.antw={ok};S.set('tf',tf);
  const neu=ABZ.find(n=>n===tf.serie);tagesfrage();kopf();if(neu)toast('Abzeichen: '+neu+' Tage am Stück!')})}

/* ---------- Blitz-Quiz ---------- */
function mische(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
function blitzListe(){const best=S.get('blitz',{}),box=q('#lr-blitz');
 box.innerHTML='<p>5 Fragen pro Abschnitt, etwa 2 Minuten. Andere Fragen als im Lektionstest. 2 Punkte je richtige Antwort.</p><div class="bl">'+
 Object.keys(D.blitz).map(k=>{const t=D.videos[k]?D.videos[k].titel:'Abschnitt '+k;return '<button class="bk" data-k="'+k+'"><span>'+esc(t)+'</span><span class="st">'+(best[k]!=null?'Bestes: '+best[k]+'/5':'neu')+'</span></button>'}).join('')+'</div>';
 box.querySelectorAll('.bk').forEach(b=>b.onclick=()=>blitzStart(b.dataset.k))}
function blitzStart(k){const fr=D.blitz[k],box=q('#lr-blitz');let n=0,r=0;
 function zeig(){const f=fr[n],opts=mische(f.a.map((t,i)=>({t,ok:i===0})));
  box.innerHTML='<p class="muted">'+esc(D.videos[k].titel)+' · Frage '+(n+1)+' von '+fr.length+'</p><p class="frage">'+esc(f.f)+'</p><div class="opts">'+
  opts.map((o,i)=>'<button class="opt" data-i="'+i+'">'+esc(o.t)+'</button>').join('')+'</div><div id="bl-fb"></div>';
  box.querySelectorAll('.opt').forEach(b=>b.onclick=()=>{const o=opts[+b.dataset.i];box.querySelectorAll('.opt').forEach((x,j)=>{x.disabled=true;if(opts[j].ok)x.classList.add('r')});
   if(o.ok){r++;b.classList.add('r');q('#bl-fb').innerHTML='<p class="ok"><strong>Richtig.</strong> '+esc(f.e)+'</p>'}
   else{b.classList.add('f');q('#bl-fb').innerHTML='<div class="thomas"><span class="ava">T</span><div><strong>Thomas, Ihr Tutor:</strong> Knapp daneben. '+esc(f.e)+'</div></div>'}
   q('#bl-fb').insertAdjacentHTML('beforeend','<button class="btn" id="bl-w">'+(n<fr.length-1?'Weiter':'Ergebnis')+'</button>');
   q('#bl-w').onclick=()=>{n++;n<fr.length?zeig():ende()}})}
 function ende(){const best=S.get('blitz',{});const neu=best[k]==null||r>best[k];if(neu){best[k]=r;S.set('blitz',best)}kopf();
  box.innerHTML='<p class="frage">'+r+' von '+fr.length+' richtig · '+(r*2)+' Punkte</p><p class="muted">'+(neu?'Neues bestes Ergebnis für diesen Abschnitt.':'Ihr bestes Ergebnis bleibt '+best[k]+'/5.')+'</p><button class="btn" id="bl-n">Nochmals</button> <button class="btn btn2" id="bl-z">Anderen Abschnitt wählen</button>';
  q('#bl-n').onclick=()=>blitzStart(k);q('#bl-z').onclick=blitzListe}
 zeig()}

/* ---------- Ampel-Spiel ---------- */
const AMP={gruen:'Grün',gelb:'Gelb',rot:'Rot'};
function spielStart(){const box=q('#lr-spiel'),sp=S.get('spiel',{best:0});
 box.innerHTML='<p>'+esc(D.spiel.regel)+'</p><p class="muted">12 Karten. Es gibt Grenzfälle; die Lösung zeigt die Einordnung nach der Faustregel der Lektion. 1 Punkt je Treffer'+(sp.best?' · Ihr Rekord: '+sp.best+'/12':'')+'.</p><button class="btn" id="sp-s">Spiel starten</button>';
 q('#sp-s').onclick=()=>{const k=mische(D.spiel.karten);let n=0,r=0;
  function zeig(){const c=k[n];box.innerHTML='<p class="muted">Karte '+(n+1)+' von '+k.length+' · '+r+' Treffer</p><div class="karte">'+esc(c.t)+'</div><div class="amp">'+
   Object.keys(AMP).map(l=>'<button class="ab '+l+'" data-l="'+l+'">'+AMP[l]+'</button>').join('')+'</div><div id="sp-fb"></div>';
   box.querySelectorAll('.ab').forEach(b=>b.onclick=()=>{const ok=b.dataset.l===c.l;if(ok)r++;box.querySelectorAll('.ab').forEach(x=>{x.disabled=true;if(x.dataset.l===c.l)x.classList.add('sel')});
    q('#sp-fb').innerHTML='<p class="'+(ok?'ok':'bad')+'"><strong>'+(ok?'Treffer: ':'Lösung: ')+AMP[c.l]+'.</strong> '+esc(c.e)+'</p><button class="btn" id="sp-w">'+(n<k.length-1?'Nächste Karte':'Ergebnis')+'</button>';
    q('#sp-w').onclick=()=>{n++;n<k.length?zeig():ende()}})}
  function ende(){const sp=S.get('spiel',{best:0});const neu=r>(sp.best||0);if(neu){sp.best=r;S.set('spiel',sp)}kopf();
   box.innerHTML='<p class="frage">'+r+' von '+k.length+' richtig eingeordnet</p><p class="muted">'+(neu?'Neuer Rekord.':'Ihr Rekord bleibt '+sp.best+'/12.')+' Tipp: Wenden Sie die Ampel jetzt auf drei Aufgaben aus Ihrer eigenen Woche an (Transferaufgabe).</p><button class="btn" id="sp-n">Nochmals spielen</button>';
   q('#sp-n').onclick=spielStart}
  zeig()}}

/* ---------- Ansicht ---------- */
function toast(t){const e=q('#lr-toast');e.textContent=t;e.hidden=false;setTimeout(()=>e.hidden=true,3500)}
function raum(an){q('#kurs').hidden=an;q('#raum').hidden=!an;const term=q('#term');if(term)term.hidden=an;
 if(an){kopf();tagesfrage();blitzListe();spielStart();scrollTo(0,0)}
 try{const u=new URL(location.href);an?u.searchParams.set('raum','1'):u.searchParams.delete('raum');history.replaceState(null,'',u)}catch(e){}}
function start(){setzeLektionsVideos();willkommen(false);
 document.querySelectorAll('[data-raum]').forEach(b=>b.onclick=()=>raum(b.dataset.raum==='1'));
 q('#lr-begr').onclick=()=>{raum(false);willkommen(true);q('#willkommen').scrollIntoView()};
 q('#lr-reset').onclick=()=>{if(q('#lr-reset').dataset.sicher!=='1'){q('#lr-reset').dataset.sicher='1';q('#lr-reset').textContent='Wirklich alles zurücksetzen? Nochmals tippen';return}
  ['tf','blitz','spiel'].forEach(k=>{try{localStorage.removeItem(P+k)}catch(e){}});q('#lr-reset').dataset.sicher='';q('#lr-reset').textContent='Fortschritt zurücksetzen';raum(true)};
 if(new URLSearchParams(location.search).get('raum')==='1'||location.hash==='#lernraum')raum(true)}
window.LR={start};
})();
