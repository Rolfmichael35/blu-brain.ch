/* Tokenized Academy: rechnet Status, Neuheiten und Werbebanner jeden Tag selbst aus dem Datum.
   Vorschau mit anderem Datum: ?datum=2027-03-05 */
(function(){
  'use strict';
  var D=JSON.parse(document.getElementById('academy-data').textContent);
  var L=document.documentElement.lang.slice(0,2)==='en'?'en':'de';
  var T=D.i18n;
  var DAY=864e5;
  function parse(s){var p=s.split('-');return Date.UTC(+p[0],+p[1]-1,+p[2])}
  function todayZurich(){
    var q=new URLSearchParams(location.search).get('datum')||new URLSearchParams(location.search).get('date');
    if(q&&/^\d{4}-\d{2}-\d{2}$/.test(q))return parse(q);
    try{var s=new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Zurich'}).format(new Date());return parse(s)}catch(e){var n=new Date();return Date.UTC(n.getFullYear(),n.getMonth(),n.getDate())}
  }
  var today=todayZurich(), launch=parse(D.launch), prelaunch=today<launch;
  function fmt(t){return new Intl.DateTimeFormat(L==='en'?'en-GB':'de-CH',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(t))}
  function fmtShort(t){return new Intl.DateTimeFormat(L==='en'?'en-GB':'de-CH',{day:'numeric',month:'short',timeZone:'UTC'}).format(new Date(t))}
  function status(rel){
    var r=parse(rel);
    if(today>=r)return (today-r)<=45*DAY?'new':'live';
    return (r-today)<=60*DAY?'soon':'planned';
  }
  var RANK={new:0,live:1,soon:2,planned:3};

  /* Kurskarten */
  var cards=[].slice.call(document.querySelectorAll('.course'));
  cards.forEach(function(c){
    var st=status(c.dataset.release), b=c.querySelector('.status'), btn=c.querySelector('.buy .btn'), r=parse(c.dataset.release);
    c.dataset.st=st;
    b.className='status '+(st==='planned'?'':st);
    if(prelaunch&&r===launch){b.textContent=T.atLaunch[L];b.className='status soon'}
    else if(st==='new')b.textContent=T.stNew[L];
    else if(st==='live')b.textContent=T.stLive[L];
    else b.textContent=T.from[L]+' '+fmtShort(r)+(new Date(r).getUTCFullYear()!==new Date(today).getUTCFullYear()?' '+new Date(r).getUTCFullYear():'');
    var available=(st==='new'||st==='live');
    if(available&&c.dataset.stripe){btn.href=c.dataset.stripe;btn.textContent=T.book[L];btn.classList.remove('ghost')}
    else if(available){btn.href='#abos';btn.textContent=T.inSub[L];btn.classList.remove('ghost')}
    else{btn.href='#warteliste';btn.textContent=T.reserve[L];btn.classList.add('ghost');btn.addEventListener('click',function(){prefill(c.dataset.code)})}
  });

  /* Filter und Suche */
  var grid=document.getElementById('grid'), state={tier:'all',series:'all',q:'',avail:false};
  function apply(){
    var n=0;
    cards.sort(function(a,b){return (RANK[a.dataset.st]-RANK[b.dataset.st])||(parse(a.dataset.release)-parse(b.dataset.release))||a.dataset.code.localeCompare(b.dataset.code)});
    cards.forEach(function(c){
      grid.appendChild(c);
      var ok=(state.tier==='all'||c.dataset.tier===state.tier)&&(state.series==='all'||c.dataset.series===state.series)
        &&(!state.q||c.textContent.toLowerCase().indexOf(state.q)>=0)&&(!state.avail||c.dataset.st==='new'||c.dataset.st==='live'||(prelaunch&&parse(c.dataset.release)===launch));
      c.hidden=!ok; if(ok)n++;
    });
    document.getElementById('count').textContent=T.count[L].replace('{n}',n).replace('{t}',cards.length);
  }
  [].forEach.call(document.querySelectorAll('[data-tier-btn]'),function(b){
    b.addEventListener('click',function(){
      state.tier=b.dataset.tierBtn;
      [].forEach.call(document.querySelectorAll('[data-tier-btn]'),function(x){x.setAttribute('aria-pressed',x===b)});
      apply();
    });
  });
  document.getElementById('series').addEventListener('change',function(e){state.series=e.target.value;apply()});
  document.getElementById('q').addEventListener('input',function(e){state.q=e.target.value.trim().toLowerCase();apply()});
  document.getElementById('avail').addEventListener('change',function(e){state.avail=e.target.checked;apply()});
  apply();

  /* Neu und demnächst: automatisch aus den Startdaten */
  var courses=D.courses.slice();
  var fresh=courses.filter(function(c){return status(c.release)==='new'}).sort(function(a,b){return parse(b.release)-parse(a.release)});
  var next=courses.filter(function(c){return parse(c.release)>today}).sort(function(a,b){return parse(a.release)-parse(b.release)});
  var spot=fresh.concat(next).slice(0,4), sp=document.getElementById('spot');
  spot.forEach(function(c){
    var r=parse(c.release), isNew=today>=r;
    var a=document.createElement('a'); a.className='spot-card'; a.href='#k-'+c.code;
    a.innerHTML='<div class="top"><span class="code"></span><span class="status '+(isNew?'new':'soon')+'"></span></div><h3></h3><span class="when"></span>';
    a.querySelector('.code').textContent=c.code;
    a.querySelector('.status').textContent=isNew?T.stNew[L]:T.soon[L];
    a.querySelector('h3').textContent=c.title[L];
    a.querySelector('.when').textContent=(isNew?T.since[L]:T.startsOn[L])+' '+fmt(r);
    sp.appendChild(a);
  });
  if(!spot.length)document.getElementById('neu').hidden=true;

  /* Werbebanner: aktive Angebote plus automatische Kurs-Neuheiten */
  var msgs=[];
  D.offers.forEach(function(o){if(today>=parse(o.from)&&today<=parse(o.to))msgs.push({tag:o.kind==='news'?T.tagNews[L]:T.tagOffer[L],news:o.kind==='news',title:o.title[L],text:o.text[L],href:o.cta==='catalog'?'#katalog':o.cta==='starter'?'#warteliste':'#warteliste',cta:o.cta==='catalog'?T.toCatalog[L]:T.toJoin[L]})});
  fresh.slice(0,2).forEach(function(c){msgs.push({tag:T.stNew[L],news:true,title:c.code+' '+c.title[L],text:T.newSince[L]+' '+fmt(parse(c.release))+'.',href:'#k-'+c.code,cta:T.toCourse[L]})});
  if(next[0])msgs.push({tag:T.soon[L],news:true,title:next[0].code+' '+next[0].title[L],text:T.startsOn[L]+' '+fmt(parse(next[0].release))+'.',href:'#k-'+next[0].code,cta:T.toCourse[L]});
  var pr=document.getElementById('promo'), i=0;
  function show(){
    if(!msgs.length){pr.hidden=true;return}
    var m=msgs[i%msgs.length];
    pr.innerHTML='<span class="tag'+(m.news?' news':'')+'"></span><p><b></b> <span></span> <a></a></p><span class="dots"></span>';
    pr.querySelector('.tag').textContent=m.tag; pr.querySelector('b').textContent=m.title;
    pr.querySelector('p span').textContent=m.text; var a=pr.querySelector('a'); a.textContent=m.cta+' →'; a.href=m.href;
    var d=pr.querySelector('.dots'); msgs.forEach(function(_,k){var e=document.createElement('i'); if(k===i%msgs.length)e.className='on'; d.appendChild(e)});
  }
  show();
  if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches)setInterval(function(){i++;show()},6500);

  /* Countdown bis zum Start */
  var cd=document.getElementById('countdown');
  if(prelaunch){var days=Math.round((launch-today)/DAY);cd.textContent=T.countdown[L].replace('{n}',days).replace('{d}',fmt(launch))}
  else{var nx=next[0];cd.textContent=nx?T.nextCourse[L].replace('{c}',nx.code+' '+nx.title[L]).replace('{d}',fmt(parse(nx.release))):''}

  /* Neueste Cases */
  var cl=document.getElementById('cases-list');
  D.cases.slice().sort(function(a,b){return parse(b.date)-parse(a.date)}).filter(function(c){return parse(c.date)<=today}).slice(0,5).forEach(function(c){
    var li=document.createElement('li'); li.innerHTML='<time></time><span></span><span class="chip"></span>';
    li.querySelector('time').textContent=fmtShort(parse(c.date)); li.querySelector('span').textContent=c.title[L];
    var ch=li.querySelector('.chip'); ch.textContent=T.tierName[c.tier][L]; ch.classList.add('lv-'+c.tier);
    cl.appendChild(li);
  });

  /* Knöpfe der Abos: Stripe-Link, sonst Vormerkung */
  [].forEach.call(document.querySelectorAll('[data-plan]'),function(b){
    var url=b.dataset.stripe;
    if(!prelaunch&&url){b.href=url}else{b.href='#warteliste';b.addEventListener('click',function(){prefill(b.dataset.plan)})}
    if(prelaunch&&b.dataset.plan!=='lobby')b.textContent=T.reservePlan[L];
  });

  /* E-Mail-Modul: Brevo-Formular (Double-Opt-in), solange nicht eingerichtet als vorbereitete E-Mail */
  var form=document.getElementById('join-form'), sel=document.getElementById('interest');
  function prefill(v){if(!sel)return;for(var k=0;k<sel.options.length;k++){if(sel.options[k].value===v){sel.selectedIndex=k;return}}}
  form.addEventListener('submit',function(e){
    if(form.getAttribute('action'))return; /* echtes Brevo-Formular */
    e.preventDefault();
    var f=new FormData(form);
    var body=T.mailBody[L].replace('{name}',f.get('FIRSTNAME')||'').replace('{mail}',f.get('EMAIL')||'').replace('{i}',sel.options[sel.selectedIndex].text).replace('{lang}',f.get('LANG')||L);
    location.href='mailto:'+D.contact+'?subject='+encodeURIComponent(T.mailSubject[L])+'&body='+encodeURIComponent(body);
    form.querySelector('.ok').style.display='block';
  });
})();
