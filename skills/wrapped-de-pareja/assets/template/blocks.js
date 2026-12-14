/* Story blocks of the couple Wrapped. Every block takes one entry of
   WRAPPED.stories and returns {c, h, auto?, steps?, sd?, step?, enter?, frame?, bar?}.
   All user text goes through md()/esc(): **bold**, *serif accent*, ~handwritten~, \n = line break. */
const W=window.WRAPPED,UI=W.ui,PEOPLE=W.people;
const N=n=>{n=+n;const s=Math.round(Math.abs(n)).toString().replace(/\B(?=(\d{3})+(?!\d))/g,UI.thousands);return (n<0?'-':'')+s};
const D=(n,d)=>{const [a,b]=Math.abs(n).toFixed(d).split('.');return (n<0?'-':'')+N(+a)+(b?UI.decimal+b:'')};
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const md=s=>esc(s).replace(/__(.+?)__/g,'<span class="acc">$1</span>').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/\*(.+?)\*/g,'<span class="ser">$1</span>').replace(/~(.+?)~/g,'<span class="hand">$1</span>').replace(/\n/g,'<br>');
/* shrink big one-line words (names, places) that would leave the screen */
function fit(root){(root||document).querySelectorAll('[data-fit]').forEach(e=>{e.style.fontSize='';for(let k=0;k<3;k++){const sw=e.scrollWidth,cw=e.clientWidth;if(!cw||sw<=cw+1)break;e.style.fontSize=(parseFloat(getComputedStyle(e).fontSize)*cw/sw*.97)+'px'}})}
const isNum=v=>typeof v==='number'&&isFinite(v);
const V=(v,dec)=>isNum(v)?(dec?D(v,dec):N(v)):esc(v);
const cnt=(v,at,dec)=>isNum(v)?`<span data-n="${v}"${at?` data-at="${at}"`:''}${dec?` data-d="${dec}"`:''}>${V(v,dec)}</span>`:esc(v);
const im=(p,extra)=>p&&p.src?`<img data-src="${esc(p.src)}" alt="${esc(p.alt||'')}" decoding="async" draggable="false" style="object-position:${esc(p.pos||'50% 40%')};${extra||''}">`:'';
const use=(id,cls,st)=>`<svg class="${cls||''}" style="${st||''}" viewBox="0 0 100 100" aria-hidden="true"><use href="#${id}"/></svg>`;
const lines=(t,d0)=>String(t??'').split('\n').map((l,i)=>`<span class="ln" style="--d:${(d0||1)+i}"><span>${md(l)}</span></span>`).join('');
const pidx=w=>{if(w===1||w==='b'||w==='B')return 1;if(w===0||w==='a'||w==='A')return 0;const i=PEOPLE.findIndex(p=>p.name===w);return i<0?0:i};
const ini=w=>esc((PEOPLE[pidx(w)].initial||PEOPLE[pidx(w)].name||'?')[0]);
let seed=11;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
const today=new Date();today.setHours(0,0,0,0);
const dparse=s=>{const [y,m,d]=String(s).split('-').map(Number);return new Date(y,(m||1)-1,d||1)};
const daysBetween=(a,b)=>Math.round((b-a)/864e5);
const songChip=d=>{const s=W.music&&W.music.song;if(!s||!s.url)return'';return `<a class="song a" style="--d:${d}" href="${esc(s.url)}" target="_blank" rel="noopener"><span class="pl"><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.5 1.5v7l6-3.5z" fill="currentColor"/></svg></span><span><b>${esc(UI.soundtrack)}: ${esc(s.title)}</b>${esc(s.artist?s.artist+' · ':'')}${esc(UI.song_hint)}</span></a>`};
const crown=`<svg class="crown" viewBox="0 0 100 50" aria-hidden="true"><path d="M6 44 12 10l20 18L50 4l18 24 20-18 6 34z" fill="var(--lem)" stroke="var(--ink)" stroke-width="5" stroke-linejoin="round"/></svg>`;
const split=(sp,dark)=>{if(!sp)return'';const a=+sp.a.value,b=+sp.b.value,t=a+b||1,wa=(a/t*100).toFixed(1),wb=(b/t*100).toFixed(1);
 return dark?`<div class="split"><div class="bar"><div style="width:${wa}%">${V(sp.a.value)}</div><div style="width:${wb}%">${V(sp.b.value)}</div></div><div class="lab"><span>${esc(sp.a.label)}</span><span>${esc(sp.b.label)}</span></div></div>`
 :`<div class="bar"><div class="gx" style="--d:6;width:${wa}%;background:var(--tan);color:var(--ink)">${V(sp.a.value)}</div><div class="gxr" style="--d:6;width:${wb}%;background:var(--pink);color:var(--cob)">${V(sp.b.value)}</div></div><div class="lab" style="color:var(--milk)"><span>${esc(sp.a.label)}</span><span>${esc(sp.b.label)}</span></div>`};
const ICONS={sun:'<circle cx="24" cy="24" r="9" fill="currentColor"/><path d="M24 3v7M24 38v7M3 24h7M38 24h7M9 9l5 5M34 34l5 5M39 9l-5 5M14 34l-5 5" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>',
 bolt:'<path d="M27 3 9 27h12l-3 18 20-26H26z" fill="currentColor"/>',
 stk:'<path d="M8 6h32a3 3 0 0 1 3 3v19L28 43H8a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z" fill="currentColor"/><path d="M43 28H31a3 3 0 0 0-3 3v12z" fill="var(--pink)"/><circle cx="17" cy="19" r="2.6" fill="var(--cob)"/><circle cx="31" cy="19" r="2.6" fill="var(--cob)"/><path d="M15 27c4 5 13 5 17 0" stroke="var(--cob)" stroke-width="3" fill="none" stroke-linecap="round"/>',
 wav:'<path d="M6 20v8M14 13v22M22 5v38M30 15v18M38 9v30M45 20v8" stroke="currentColor" stroke-width="4.6" stroke-linecap="round"/>',
 flag:'<path d="M10 4v41" stroke="currentColor" stroke-width="4.6" stroke-linecap="round"/><path d="M12 7c9-5 14 5 27 0v20c-13 5-18-5-27 0z" fill="currentColor"/>',
 ja:'<path d="M6 6h36a3 3 0 0 1 3 3v22a3 3 0 0 1-3 3H24l-11 10V34H6a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z" fill="currentColor"/><text x="24" y="27" text-anchor="middle" style="font:900 16px var(--fd),sans-serif;fill:var(--cob)">JA</text>',
 cam:'<rect x="4" y="13" width="40" height="28" rx="5" fill="currentColor"/><path d="M16 13l4-6h8l4 6z" fill="currentColor"/><circle cx="24" cy="27" r="8" fill="var(--cob)"/><circle cx="24" cy="27" r="4" fill="currentColor"/>',
 moon:'<path d="M32 4a20 20 0 1 0 12 28A17 17 0 0 1 32 4z" fill="currentColor"/>',
 phone:'<path d="M14 4h20a3 3 0 0 1 3 3v34a3 3 0 0 1-3 3H14a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3z" fill="currentColor"/><circle cx="24" cy="38" r="2.4" fill="var(--cob)"/>',
 heart:'<path d="M24 43C10 31 3 23 3 14a10.5 10.5 0 0 1 21-3 10.5 10.5 0 0 1 21 3c0 9-7 17-21 29z" fill="currentColor"/>',
 star:'<path d="M24 3l6 14 15 1-11 10 4 15-14-8-14 8 4-15L3 18l15-1z" fill="currentColor"/>',
 chat:'<path d="M6 6h36a3 3 0 0 1 3 3v22a3 3 0 0 1-3 3H24l-11 10V34H6a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z" fill="currentColor"/>'};
function burst(host,n){if(RM)return;const c=document.createElement('div');c.className='conf';const cols=['var(--lem)','var(--pink)','var(--tan)','var(--milk)','var(--sky)'];let h='';for(let i=0;i<(n||30);i++){const a=Math.random()*6.283,r=90+Math.random()*190;h+=`<i style="--x:${(Math.cos(a)*r)|0}px;--y:${(Math.sin(a)*r*.9+60)|0}px;--r:${(Math.random()*900-450)|0}deg;--s:${(7+Math.random()*9)|0}px;--c:${cols[i%5]};animation-delay:${(Math.random()*.12).toFixed(2)}s"></i>`}c.innerHTML=h;host.appendChild(c);setTimeout(()=>c.remove(),1700)}

const B={};
/* ---------- intro ---------- */
B.intro=s=>{const ph=(s.photos||[]).slice(0,5);const L=[[1,3,58,29,-6,'-120%','-40%'],[60,0,38,42,5,'140%','-60%'],[3,35,36,47,4,'-140%','40%'],[37,45,35,45,-4,'0%','160%'],[68,47,31,37,7,'150%','80%']];
 const a=s.title_a||PEOPLE[0].name,b=s.title_b||PEOPLE[1].name;
 return {c:'intro',auto:0,h:`
 <div class="pile">
  ${ph.map((p,k)=>{const [l,t,w,h,r,fx,fy]=L[k];return `<div class="card a drop" style="left:${l}%;top:${t}%;width:${w}%;height:${h}%;transform:rotate(${r}deg);--fx:${fx};--fy:${fy};--fr:${-r*4}deg;--d:${k*1.5};z-index:${k+1}">${im(p)}</div>`}).join('')}
  <div class="yr a pop" style="--d:9"><div class="spin" style="width:100%;height:100%">${use('burst')}</div><span class="ser">${esc(s.year||W.year)}</span></div>
 </div>
 <h1><span class="ln" data-fit style="--d:5"><span>${esc(a)}</span></span><span class="ln" data-fit style="--d:6.5"><span><span class="ser">${esc(s.and||(W.lang==='es'?'y':'&'))}</span> ${esc(b)}</span></span></h1>
 ${s.song!==false?songChip(9):''}
 <div class="row a" style="--d:10"><button class="cta" data-go>${esc(s.button||UI.start)}</button><p class="hint">${md(s.hint||UI.hint)}</p></div>`}};

/* ---------- chat (approved quotes only) ---------- */
B.chat=s=>{const me=pidx(s.me??1),other=1-me,ct=s.contact||{};let t=1.2;
 const msgs=(s.messages||[]).slice(0,5).map(m=>{const r=pidx(m.who)===me;const h=`<div class="m${r?' r':''}" style="--t:${t.toFixed(1)}s"><i class="dots"><b></b><b></b><b></b></i><p>${esc(m.text).replace(/\n/g,'<br>')}${m.time?`<time>${esc(m.time)}</time>`:''}</p></div>`;t+=1.5+Math.min(1.2,String(m.text).length/60);return h}).join('');
 const nm=ct.name||PEOPLE[other].name;
 return {c:'chat',auto:Math.max(9000,(t+4)*1000),h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 <div class="phone a pop" style="--d:3;--r0:3deg">
  <div class="ph-h"><span class="av">${ini(other)}</span><div><div class="nm${ct.rename?' rn':''}"><span class="n1">${esc(nm)}</span>${ct.rename?`<span class="n2">${esc(ct.rename)}</span>`:''}</div><small>${esc(ct.status||'')}</small></div></div>
  ${msgs}
 </div>
 ${s.note?`<div class="chatnote"><p class="hand late2">${md(s.note)}</p></div>`:''}
 ${s.caption?`<p class="p end late3" style="color:var(--milk)">${md(s.caption)}</p>`:''}
 ${use('spark','dec spin','width:22%;right:-5%;top:9%;fill:var(--lem);--sp:18s')}`}};

/* ---------- counter: live days since a date ---------- */
B.counter=s=>{const n=Math.max(0,daysBetween(dparse(s.since),today));const cd=s.card;
 return {c:'days',h:`
 <p class="k a">${md(s.kicker)}</p>
 <div class="giant a" style="--d:1" data-n="${n}">${N(n)}</div>
 <h2 class="a" style="--d:2">${esc(s.unit||UI.days)} ${s.accent?`<span class="ser" style="color:var(--cob)">${md(s.accent)}</span>`:''}</h2>
 ${cd?`<div class="night end a" style="--d:4">
  ${use('moon','mn floaty')}
  ${[[62,14],[74,40],[48,30]].map(([l,t],k)=>`<span class="tw" style="position:absolute;left:${l}%;top:${t}%;animation-delay:${k*.5}s">${use('spark','','width:calc(var(--u)*'+(2.4+k)+');fill:var(--milk)')}</span>`).join('')}
  <p class="k">${md(cd.kicker)}</p>
  <p class="p">${md(cd.text)}</p>
  ${cd.bubble?`<div class="bub a pop" style="--d:9;--r0:6deg">${md(cd.bubble)}${cd.meta?`<small>${esc(cd.meta)}</small>`:''}</div>`:''}
 </div>`:''}
 ${s.sticker?`<div class="dec a pop" style="--d:5;width:52%;aspect-ratio:1;right:4%;top:39%"><div class="spin" style="--sp:40s">${use('burst','','fill:var(--tan)')}</div><span class="hand" style="position:absolute;inset:0;display:grid;place-items:center;text-align:center;font-size:calc(var(--u)*7.6);line-height:.9;transform:rotate(-9deg);color:var(--ink)">${md(s.sticker)}</span></div>`:''}
 <div class="dec a pop" style="--d:7;width:17%;left:9%;top:50%"><div class="beat">${use('heart','','fill:var(--cob)')}</div></div>`}};

/* ---------- bignum: total messages + optional words split ---------- */
B.bignum=s=>{const bubs=Array.from({length:11},(_,k)=>{const w=40+rnd()*70;return `<i style="left:${rnd()*88}%;--w:${w|0}px;--t:${7+rnd()*7}s;--dl:-${rnd()*12}s;--dx:${(rnd()*80-40)|0}px;--c:${['color-mix(in srgb,var(--cob) 50%,transparent)','color-mix(in srgb,var(--pink) 22%,transparent)','color-mix(in srgb,var(--tan) 28%,transparent)'][k%3]}"></i>`}).join('');
 return {c:'',h:`
 <div class="bubs">${bubs}</div>
 <p class="k a" style="color:var(--milk)">${md(s.kicker)}</p>
 <div class="giant a" style="--d:1"${isNum(s.value)?` data-n="${s.value}"`:''}>${V(s.value)}</div>
 <h2 class="a" style="--d:2;color:var(--milk)">${md(s.unit)}</h2>
 ${s.text?`<p class="p a" style="--d:3;color:var(--milk)">${md(s.text)}</p>`:''}
 ${s.split?`<div class="split end a" style="--d:5">
  ${s.split.kicker?`<p class="k" style="color:var(--lem)">${md(s.split.kicker)}</p>`:''}
  ${split(s.split)}
  ${s.split.note?`<p class="p" style="color:var(--milk);margin-top:calc(var(--u)*2)">${md(s.split.note)}</p>`:''}
 </div>`:''}`}};

/* ---------- versus: who writes more ---------- */
B.versus=s=>{const r=[s.a,s.b].map(x=>({...x,v:+x.value}));const mx=Math.max(r[0].v,r[1].v)||1;const wi=r[0].v>=r[1].v?0:1;const order=wi===0?[0,1]:[1,0];
 return {c:'',h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 <div class="race">
  ${order.map((k,j)=>{const x=r[k];const win=j===0;return `<div class="lane${win?' win':''} a left" style="--d:${3+j}"><span class="av" style="${win?'background:var(--ink);color:var(--lem);':''}position:relative">${ini(x.name)}${win?crown:''}</span><div class="track"><div class="fill" style="--w:${Math.max(18,x.v/mx*100).toFixed(1)}%;--d:${4+j}"><span data-n="${x.v}" data-at="${700+j*100}">${N(x.v)}</span></div></div></div>`}).join('')}
  ${s.note?`<p class="k a" style="--d:8">${md(s.note)}</p>`:''}
 </div>
 ${s.twist?`<div class="twist end a pop" style="--d:12;--r0:-4deg">
  <p class="k">${md(s.twist.kicker)}</p>
  <h3>${md(s.twist.heading)}</h3>
  ${split(s.twist.split,true)}
  ${s.twist.note?`<p class="p" style="font-size:calc(var(--u)*3.9)">${md(s.twist.note)}</p>`:''}
 </div>`:''}
 ${use('flower','dec spin','width:30%;right:-9%;top:6%;fill:var(--lem);--sp:30s')}`}};

/* ---------- months: bars + record-day calendar ---------- */
B.months=s=>{const bars=s.bars||[];const mx=Math.max(...bars.map(b=>+b.value),1);const hot=s.hot??bars.findIndex(b=>+b.value===mx);const rec=s.record;let calh='';
 if(rec&&rec.date){const d=dparse(rec.date),y=d.getFullYear(),m=d.getMonth(),first=(new Date(y,m,1).getDay()+6)%7,nd=new Date(y,m+1,0).getDate(),hi=(rec.highlight||[]).map(x=>dparse(x).getDate());
  calh=(UI.weekdays_short||['L','M','X','J','V','S','D']).map(x=>`<span class="hd">${esc(x)}</span>`).join('')+'<span></span>'.repeat(first)+Array.from({length:nd},(_,i)=>{const dd=i+1,t=dd===d.getDate()?'t1':hi.includes(dd)?'t5':'';return `<span class="${t}" style="--d:${t?Math.max(0,hi.indexOf(dd)):0}">${dd}</span>`}).join('')}
 return {c:'',auto:9500,h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 ${s.value!=null?`<p class="mid a" style="--d:2;color:var(--milk);margin-top:calc(var(--u)*-2)">${cnt(s.value)} <span style="font-size:.42em;color:var(--ink)">${md(s.unit)}</span></p>`:''}
 <div class="mb">${bars.map((b,i)=>`<div class="${i===hot?'hot':''}"><b class="gy" style="--h:${(+b.value/mx*100).toFixed(1)}%;--d:${i}"></b>${esc(b.label)}</div>`).join('')}</div>
 ${rec?`<div class="calc a" style="--d:9;margin-top:auto">
  <div class="cal" aria-hidden="true">${calh}</div>
  <div><p class="k">${md(rec.kicker)}</p><div class="mid">${cnt(rec.value,1500)}</div><p class="p">${md(rec.text)}</p></div>
 </div>`:''}
 ${s.note?`<p class="p a" style="--d:11">${md(s.note)}</p>`:''}`}};

/* ---------- streak ---------- */
B.streak=s=>{const n=Math.min(120,+s.value||0);
 return {c:'',h:`
 <p class="k a">${md(s.kicker)}</p>
 <div class="giant a" style="--d:1;color:var(--lem)"${isNum(s.value)?` data-n="${s.value}"`:''}>${V(s.value)}</div>
 <h2 class="a" style="--d:2;font-size:calc(var(--u)*14)">${md(s.heading)}</h2>
 <div class="end" style="display:grid;gap:calc(var(--u)*3.4)">
  <div class="dots96" aria-hidden="true">${Array.from({length:n},(_,i)=>`<i style="--n:${i}"></i>`).join('')}</div>
  <div class="rng a fade" style="--d:8"><span>${esc(s.from_label)}</span><span>${esc(s.to_label)}</span></div>
  ${s.note?`<p class="p a" style="--d:10;color:var(--milk)">${md(s.note)}</p>`:''}
 </div>
 <div class="flame dec a pop" style="--d:3"><svg class="wob" viewBox="0 0 100 120" style="transform-origin:50% 100%" aria-hidden="true"><path d="M50 4c8 26 38 40 38 74a38 38 0 0 1-76 0c0-18 10-28 16-40 6 12 12 14 14 6 2-14 2-28 8-40z" fill="var(--tan)"/><path d="M50 60c8 12 18 18 18 32a18 18 0 0 1-36 0c0-12 12-18 18-32z" fill="var(--lem)"/></svg></div>`}};

/* ---------- weekdays ---------- */
B.weekdays=s=>{const d=s.days||[];const mx=Math.max(...d.map(x=>+x.value),1);const top=d.findIndex(x=>+x.value===mx);
 return {c:'',h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 <div class="wd" style="position:relative;margin-top:calc(var(--u)*2)">
  ${d.map((x,i)=>`<div class="r ${i===top?'top':i>4?'we':''}"><span>${esc(x.label)}</span><div class="t" style="--w:${(+x.value/mx*78).toFixed(1)}%"><div class="b gx" style="--d:${i*1.4}"></div><span class="v a fade" style="--d:${i*1.4+6}">${V(x.value)}</span></div></div>`).join('')}
  ${s.sticker?`<div class="together a pop" style="--d:14;right:calc(var(--u)*-2);bottom:calc(var(--u)*-6);position:absolute"><div class="spin" style="width:100%;height:100%;--sp:34s">${use('burst')}</div><span class="hand">${md(s.sticker)}</span></div>`:''}
 </div>
 ${s.note?`<p class="p end a" style="--d:16">${md(s.note)}</p>`:''}`}};

/* ---------- clock: 24 h radial ---------- */
B.clock=s=>{const ph=s.hours||[];const mx=Math.max(...ph,1),pk=ph.indexOf(mx);
 const hrs=ph.map((v,h)=>{const len=6+v/mx*72;return `<path class="hr draw ${h===pk?'pk':(h<7||h>22)?'nt':''}" pathLength="1" d="M0-56V${-(56+len).toFixed(1)}" transform="rotate(${(h-12)*15})" style="--d:${h*.55};--dd:.7s"/>`}).join('');
 const lg=s.legend||[];
 return {c:'',auto:9500,h:`
 <p class="k a" style="color:var(--milk)">${md(s.kicker)}</p>
 <h2><span class="ln" style="--d:1"><span>${md(s.heading)}</span></span><span class="ln" style="--d:2"><span style="color:var(--lem)">${md(s.accent)}</span></span></h2>
 <div class="clock a fade" style="--d:2"><svg viewBox="-158 -158 316 316" role="img" aria-label="${esc(s.aria||'')}">
  <circle r="46" fill="none" stroke="color-mix(in srgb,var(--milk) 14%,transparent)" stroke-width="1.5"/>
  <circle r="138" fill="none" stroke="color-mix(in srgb,var(--milk) 14%,transparent)" stroke-width="1.5" stroke-dasharray="2 7"/>
  ${hrs}
  <text y="-145" text-anchor="middle">12 h</text><text x="147" y="4" text-anchor="middle">18 h</text><text y="153" text-anchor="middle">0 h</text><text x="-147" y="4" text-anchor="middle">6 h</text>
  <text class="ctr" y="8" text-anchor="middle">${esc(s.center||String(pk).padStart(2,'0')+':00')}</text><text class="ctr2" y="24" text-anchor="middle">${esc(s.center_sub||'')}</text>
 </svg></div>
 ${lg.length?`<div class="legend a" style="--d:14"><span><i style="background:var(--tan)"></i>${esc(lg[0])}</span><span><i style="background:var(--pink)"></i>${esc(lg[1]||'')}</span><span><i style="background:var(--lem)"></i>${esc(lg[2]||'')}</span></div>`:''}
 ${s.note?`<p class="p a" style="--d:15;color:var(--milk)">${md(s.note)}</p>`:''}`}};

/* ---------- phrases: word of the year + duel bars ---------- */
B.phrases=s=>{const rows=(s.rows||[]).slice(0,4);const nm=s.names||[PEOPLE[0].name,PEOPLE[1].name];
 return {c:'amor',auto:9500,h:`
 <p class="k a">${md(s.kicker)}</p>
 <div class="word ser a" data-fit style="--d:1">${esc(s.word)}</div>
 <h2 class="a" style="--d:2;color:var(--ink);margin-top:calc(var(--u)*2)">${cnt(s.count)} ${md(s.count_unit)}</h2>
 <div class="hup" aria-hidden="true">${Array.from({length:9},(_,k)=>`<svg viewBox="0 0 100 100" style="left:${(8+rnd()*80)|0}%;--w:${(18+rnd()*26)|0}px;--t:${(3.4+rnd()*2.6).toFixed(1)}s;--dl:${(rnd()*4).toFixed(1)}s;--dx:${(rnd()*60-30)|0}px;--r:${(rnd()*50-25)|0}deg;--c:${['var(--tan)','var(--cob)','var(--red)','var(--milk)'][k%4]}"><use href="#heart"/></svg>`).join('')}</div>
 <div class="duel end">
  <div class="hd a" style="--d:4"><span>${esc(nm[0])}</span><span></span><span>${esc(nm[1])}</span></div>
  ${rows.map((r,i)=>{const a=+r.a,l=+r.b,m=Math.max(a,l,1),wa=a/m*100,wl=l/m*100;return `<div class="r a" style="--d:${5+i}"><p class="q">${md(r.label)}</p><div class="bb"><div style="--w:${wa.toFixed(1)}%"><i class="gxr" style="--d:${8+i*2}"></i><b class="${wa<34?'out':''}">${N(a)}</b></div><div style="--w:${wl.toFixed(1)}%"><i class="gx" style="--d:${8+i*2}"></i><b class="${wl<34?'out':''}">${N(l)}</b></div></div></div>`}).join('')}
  ${s.note?`<p class="p a" style="--d:12;color:var(--ink)">${md(s.note)}</p>`:''}
 </div>
 ${[[72,7,16,0],[86,19,9,.6],[60,21,7,1.1]].map(([l,t,w,dl])=>`<span class="dec floaty" style="left:${l}%;top:${t}%;width:${w}%;animation-delay:-${dl}s">${use('heart','hrt','position:static;width:100%')}</span>`).join('')}`}};

/* ---------- awards (stepped) ---------- */
B.awards=s=>{const AW=(s.items||[]).slice(0,6);
 return {c:'aw',steps:AW.length,sd:4300,h:`
 <p class="k a" style="color:var(--milk)">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 <div class="stagebox"><div class="awc"></div></div>
 <div class="awrow" aria-hidden="true" style="grid-template-columns:repeat(${AW.length},1fr)">${AW.map(()=>'<div></div>').join('')}</div>`,
 step(k,sec){const a=AW[k],box=sec.querySelector('.awc');box.classList.remove('go');
  box.innerHTML=`<div class="medal"><div class="spin" style="position:absolute;inset:0;--sp:22s">${use('burst','','width:100%;height:100%;fill:var(--lem)')}</div><div class="in"><svg viewBox="0 0 48 48" aria-hidden="true">${ICONS[a.icon]||ICONS.star}</svg></div></div><p class="cat">${md(a.title)}</p><div class="who disp" data-fit>${esc(a.winner)}</div><div class="num">${V(a.value)}</div><p class="p">${md(a.text)}</p>`;
  fit(sec);void box.offsetWidth;box.classList.add('go');
  [...sec.querySelectorAll('.awrow div')].forEach((d,i)=>{d.classList.toggle('got',i<=k);d.classList.toggle('now',i===k);d.textContent=i<=k?String(AW[i].winner||'?')[0]:''});
  clearTimeout(this.ct);this.ct=setTimeout(()=>{if(S[cur]===this&&stepK===k)burst(sec.querySelector('.stagebox'))},RM?0:800)}}};

/* ---------- emoji ---------- */
B.emoji=s=>({c:'emo',h:`
 <p class="k a" style="align-self:flex-start">${md(s.kicker)}</p>
 <div class="hbox">
  <div class="ring spin" style="--sp:50s"></div>
  ${[[8,12,9],[82,8,6],[88,62,10],[4,70,7],[70,86,5],[22,90,6]].map(([l,t,w],k)=>`<span class="dec tw" style="left:${l}%;top:${t}%;width:${w}%;animation-delay:${k*.3}s">${use('heart','mini','position:static;width:100%')}</span>`).join('')}
  <div class="a pop" style="--d:1"><div class="big beat">${esc(s.emoji)}</div></div>
 </div>
 <h2 class="a" style="--d:3">${cnt(s.count,600)} ${md(s.unit)}${s.accent?` <span class="ser" style="color:var(--tan)">${md(s.accent)}</span>`:''}</h2>
 ${s.card?`<div class="ecard a pop" style="--d:7;--r0:3deg"><div class="mid">${s.card.prefix!=null?esc(s.card.prefix):'×'}${cnt(s.card.value,1300)}</div><p class="p">${md(s.card.text)}</p></div>`:''}`});

/* ---------- quiz (no auto-advance) ---------- */
B.quiz=s=>{const qs=(s.questions||[]).slice(0,6);const opts=s.options||[PEOPLE[0].name,PEOPLE[1].name];
 return {c:'quiz',auto:0,qs,msgs:s.messages||{},h:`
 <div class="play">
  <p class="k">${md(s.kicker)}</p>
  <div class="pips">${qs.map(()=>'<i></i>').join('')}</div>
  <p class="q disp"></p>
  <div class="opts">${opts.map((o,k)=>`<button data-a="${esc(o)}"><span class="av"${k?' style="background:var(--cob);color:var(--milk)"':''}>${esc(String(o)[0])}</span>${esc(o)}</button>`).join('')}</div>
  <p class="res" aria-live="polite"></p>
 </div>
 <div class="qfin">
  <p class="k">${esc(UI.result)}</p>
  <div class="score disp"><span class="qsc">0</span><small>/${qs.length}</small></div>
  <h2 class="qmsg"></h2>
  <p class="p qsub"></p>
  <button class="cta end" data-next>${esc(UI.continue)}</button>
 </div>
 ${use('spark','dec spin','width:26%;right:-7%;top:7%;fill:var(--lem);--sp:20s')}`,
 enter(sec){quizStart(this,sec)}}};

/* ---------- map (coastline baked by build.py) ---------- */
B.map=s=>{const M=s.baked;if(!M)return B.text({kicker:s.kicker,heading:s.heading});const PL=M.places;const n=PL.length;
 const segs=PL.slice(1).map((b,i)=>{const a=PL[i],dx=b.x-a.x,dy=b.y-a.y,l=Math.hypot(dx,dy),k=l>40?.2:.35,cx=(a.x+b.x)/2-dy*k,cy=(a.y+b.y)/2+dx*k;return `<path class="rt" d="M${a.x} ${a.y}Q${cx.toFixed(1)} ${cy.toFixed(1)} ${b.x} ${b.y}"/>`}).join('');
 return {c:'',auto:Math.max(9000,2600+n*700),h:`
 <p class="k a" style="color:var(--milk)">${md(s.kicker)}</p>
 <h2 class="a" style="--d:1">${md(s.heading)}</h2>
 <div class="mapbox a fade" style="--d:2"><svg viewBox="0 0 ${M.W} ${M.H}" role="img" aria-label="${esc(s.aria||s.heading||'')}">
  <path class="rest" d="${M.rest}"/><path class="vis" d="${M.vis}"/>
  ${segs}
  ${PL.map((p,i)=>`<circle class="pt${i?'':' home'}" cx="${p.x}" cy="${p.y}" r="${i?3.6:5}"/>`).join('')}
  ${PL.map((p,i)=>p.lab?`<text data-i="${i}" x="${p.lab[0]}" y="${p.lab[1]}" text-anchor="${p.lab[2]}">${esc(p.name)}</text>`:'').join('')}
  <circle class="head" r="3.2" cx="${PL[0].x}" cy="${PL[0].y}"/>
 </svg></div>
 <div class="mapcap">
  <div class="now"><b class="mapn">01/${String(n).padStart(2,'0')}</b><span class="mapp">${esc(PL[0].name)}</span></div>
  <div class="cts">${M.countries.map(c=>`<span class="pill">${esc(c)}</span>`).join('')}</div>
 </div>`,
 enter(sec){const m=this.m||(this.m={seg:[...sec.querySelectorAll('.rt')],pt:[...sec.querySelectorAll('.pt')],tx:[...sec.querySelectorAll('.mapbox text')],hd:sec.querySelector('.head'),n:sec.querySelector('.mapn'),p:sec.querySelector('.mapp'),ct:[...sec.querySelectorAll('.cts .pill')]});
  if(!m.seg.length){m.pt.forEach(c=>c.classList.add('v'));m.tx.forEach(x=>x.classList.add('v'));m.ct.forEach(c=>c.classList.add('v'));return}
  if(!m.len)m.len=m.seg.map(x=>x.getTotalLength());
  m.seg.forEach((x,i)=>{x.style.strokeDasharray=m.len[i];x.style.strokeDashoffset=m.len[i]});m.idx=-2;m.k=-1;this.frame(0,sec)},
 frame(t,sec){const m=this.m;if(!m||!m.seg.length)return;const ns=m.seg.length,T=Math.max(4000,ns*650),p=RM?1:Math.min(1,Math.max(0,(t-1300)/T)),f=p*ns,k=Math.min(ns-1,Math.floor(f));let fr=p>=1?1:f-k;fr=fr*fr*(3-2*fr);
  if(k!==m.k){m.k=k;m.seg.forEach((x,i)=>{if(i<k)x.style.strokeDashoffset=0;else if(i>k)x.style.strokeDashoffset=m.len[i]})}
  m.seg[k].style.strokeDashoffset=m.len[k]*(1-fr);
  const q=m.seg[k].getPointAtLength(m.len[k]*fr);m.hd.setAttribute('cx',q.x.toFixed(1));m.hd.setAttribute('cy',q.y.toFixed(1));
  const idx=t<700&&!RM?-1:p>=1?ns:k+(fr>.82?1:0);
  if(idx!==m.idx){m.idx=idx;m.pt.forEach((c,i)=>c.classList.toggle('v',i<=idx));m.tx.forEach(x=>x.classList.toggle('v',+x.dataset.i<=idx));
   const j=Math.max(0,idx);m.n.textContent=String(j+1).padStart(2,'0')+'/'+String(PL.length).padStart(2,'0');m.p.textContent=PL[j].name;
   const seen=new Set(PL.slice(0,j+1).map(x=>x.c));m.ct.forEach((c,i)=>c.classList.toggle('v',idx>=0&&seen.has(i)))}}}};

/* ---------- photo stories (months / trips) ---------- */
const mlab=(t,d)=>t?`<div class="mlab a pop" style="--d:${d||0}"><span class="pill">${esc(t)}</span></div>`:'';
const cap=(h,p,d)=>`<div class="cap"><h2>${lines(h,d||3)}</h2>${p?`<p class="p a" style="--d:${(d||3)+2}">${md(p)}</p>`:''}</div>`;
const tag=(p,tt,st)=>p&&p.tag?`<span class="tag${tt?' tt':''}"${st?` style="${st}"`:''}>${esc(p.tag)}</span>`:'';
const pol=(p,st,d,fx,fy)=>p?`<div class="pol a drop" style="${st};--d:${d};--fx:${fx||'0'};--fy:${fy||'-140%'}"><div class="pi">${im(p)}</div><span class="hand">${esc(p.cap||p.tag||'')}</span></div>`:'';
const flakes=sym=>Array.from({length:16},()=>`<svg viewBox="0 0 100 100" style="left:${rnd()*96}%;--w:${(10+rnd()*20)|0}px;--o:${(.35+rnd()*.6).toFixed(2)};--t:${(7+rnd()*8).toFixed(1)}s;--dl:-${(rnd()*14).toFixed(1)}s;--dx:${(rnd()*120-60)|0}px"><use href="#${sym}"/></svg>`).join('');
const leavesH=()=>Array.from({length:13},(_,k)=>`<svg viewBox="0 0 100 100" style="left:${(rnd()*100)|0}%;--w:${(16+rnd()*18)|0}px;--t:${(8+rnd()*7).toFixed(1)}s;--dl:-${(rnd()*14).toFixed(1)}s;--dx:${(rnd()*160-80)|0}px;--r1:${(rnd()*400-200)|0}deg;--r2:${(rnd()*700-350)|0}deg;--c:${['var(--lem)','#ffb800','var(--tan)'][k%3]}"><use href="#leaf"/></svg>`).join('');
const waveH=()=>Array.from({length:3},(_,r)=>`<path d="M0 ${10+r*14}${' q12.5 -9 25 0 t25 0'.repeat(12)}" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" opacity="${1-r*.25}"/>`).join('');
const stampSvg=(id,txt,mid)=>`<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="47" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="50" cy="50" r="24" fill="none" stroke="currentColor" stroke-width="2"/><path id="${id}" d="M50 50m-33 0a33 33 0 1 1 66 0a33 33 0 1 1-66 0" fill="none"/><text><textPath href="#${id}">${esc(txt)}</textPath></text><text x="50" y="54.5" text-anchor="middle" style="font-size:13px;letter-spacing:0">${esc(mid)}</text></svg>`;
let stampN=0;
const STK={heart:(d)=>`<span class="stk a pop" style="--d:${d};right:2%;bottom:4%;width:24%;aspect-ratio:1"><span class="beat" style="display:block">${use('heart','','fill:var(--red)')}</span></span>`,
 flower:(d)=>use('flower','stk spin',`width:20%;right:-4%;bottom:26%;fill:var(--pink);--sp:24s`),
 spark:(d)=>use('spark','stk spin','width:18%;left:6%;top:12%;fill:var(--tan);--sp:16s'),
 arrow:(d)=>`<span class="stk a pop" style="--d:${d};right:1%;bottom:3%;width:22%;aspect-ratio:1;transform:rotate(-90deg);--r0:-130deg">${use('arrow','','fill:var(--lem)')}</span>`,
 burst:(d)=>`<div class="stk a pop" style="--d:0;left:25%;top:-6%;width:50%;aspect-ratio:1;z-index:0"><div class="spin" style="--sp:40s">${use('burst','','fill:var(--lem)')}</div></div>`};
const LAY={
 hero:(P,s)=>`${s.deco==='mountains'||s.deco==='snow'?`<svg class="mtn a" style="--d:1" viewBox="0 0 400 130" preserveAspectRatio="none" aria-hidden="true"><path d="M0 130V92l44-52 36 38 52-70 58 76 44-44 54 60 50-62 62 58v34z" fill="color-mix(in srgb,var(--milk) 28%,transparent)"/><path d="M0 130v-18l60-46 40 30 56-64 62 66 40-30 60 44 82-52v70z" fill="var(--milk)"/></svg>`:''}
  <div class="pc a drop" style="left:1%;right:1%;top:11%;${s.deco==='mountains'||s.deco==='snow'?'aspect-ratio:1/1.02':'bottom:'+(s.note?'12%':'5%')};transform:rotate(-3deg);--d:1;--fr:14deg"><div class="f">${im(P[0])}</div>${tag(P[0])}</div>
  ${s.note?`<p class="note hand a" style="--d:7;right:4%;${s.deco==='mountains'||s.deco==='snow'?'top:calc(11% + var(--u)*97)':'bottom:0'}">${md(s.note)}</p>`:''}`,
 duo:(P,s)=>`<div class="pc a drop" style="left:0;width:62%;top:4%;height:56%;transform:rotate(-5deg);--d:1;--fx:-120%;--fy:-20%;z-index:1"><div class="f">${im(P[0])}</div>${tag(P[0])}</div>
  <div class="pc a drop" style="right:0;width:62%;bottom:0;height:56%;transform:rotate(4deg);--d:3;--fx:120%;--fy:20%;z-index:2"><div class="f k2">${im(P[1])}</div>${tag(P[1],1)}</div>
  ${s.note?`<p class="note hand a" style="--d:7;left:2%;bottom:8%">${md(s.note)}</p>`:''}`,
 polaroids:(P,s)=>`${pol(P[0],'right:0;top:3%;width:50%;height:46%;transform:rotate(6deg);z-index:1',2,'140%','-20%')}
  ${pol(P[1],'left:3%;top:50%;width:46%;height:46%;transform:rotate(-4deg);z-index:2',3.5,'-140%','40%')}
  ${pol(P[2],'left:20%;top:17%;width:60%;height:62%;transform:rotate(-2deg);z-index:3',5,'0','160%')}`,
 grid3:(P,s)=>`<div class="f a" style="position:absolute;left:0;right:0;top:3%;height:44%;--d:1">${im(P[0])}${tag(P[0])}</div>
  <div class="f k2 a left" style="position:absolute;left:0;width:48.6%;top:49.5%;bottom:0;--d:2.5">${im(P[1])}${tag(P[1])}</div>
  <div class="f a right" style="position:absolute;right:0;width:48.6%;top:49.5%;bottom:0;--d:3.5">${im(P[2])}${tag(P[2])}</div>`,
 postcards:(P,s)=>{const st=s.stamps||[];return `<div class="pc a drop" style="left:0;width:88%;top:7%;aspect-ratio:16/10.4;transform:rotate(-4deg);--d:1;--fx:-120%;--fy:-30%"><div class="f">${im(P[0])}</div>${tag(P[0])}</div>
  ${P[1]?`<div class="pc a drop" style="right:0;width:88%;top:38%;aspect-ratio:16/10.4;transform:rotate(3deg);--d:3;--fx:120%;--fy:10%;z-index:2"><div class="f">${im(P[1])}</div>${tag(P[1],1)}</div>`:''}
  ${P[2]?`<div class="pc a drop" style="left:5%;width:35%;bottom:0;height:35%;transform:rotate(-6deg);--d:5;--fx:-60%;--fy:150%;z-index:3"><div class="f k2">${im(P[2])}</div></div>`:''}
  ${st[0]?`<div class="stamp a slam" style="--d:8;right:1%;top:1%;--r0:14deg;transform:rotate(14deg)">${stampSvg('sp'+(++stampN),st[0].text,st[0].mid)}</div>`:''}
  ${st[1]?`<div class="stamp a slam" style="--d:10;right:6%;bottom:2%;--r0:-10deg;transform:rotate(-10deg);color:var(--cob)">${stampSvg('sp'+(++stampN),st[1].text,st[1].mid)}</div>`:''}`},
 quad:(P,s)=>`<div class="pc a drop" style="left:0;width:44%;top:9%;height:54%;transform:rotate(-8deg);--d:1;--fx:-80%;--fy:120%;--fr:-30deg;z-index:1"><div class="f">${im(P[0])}</div>${tag(P[0])}</div>
  <div class="pc a drop" style="right:0;width:44%;top:9%;height:54%;transform:rotate(8deg);--d:2.5;--fx:80%;--fy:120%;--fr:30deg;z-index:1"><div class="f">${im(P[1])}</div>${tag(P[1],1,'left:auto;right:calc(var(--u)*5)')}</div>
  <div class="pc a drop" style="left:27%;width:46%;top:3%;height:58%;--d:4;--fy:130%;--fr:0deg;z-index:2"><div class="f k2">${im(P[2])}</div>${tag(P[2])}</div>
  ${P[3]?`<div class="pc a drop" style="left:12%;right:12%;bottom:0;height:33%;transform:rotate(2deg);--d:6;--fy:160%;z-index:3"><div class="f">${im(P[3])}</div>${tag(P[3])}</div>`:''}`,
 trail:(P,s)=>`<svg class="dec" style="inset:0;width:100%;height:100%" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="M30 6C92 8 98 30 62 40S2 56 40 70s52 18 14 28" fill="none" stroke="var(--lem)" vector-effect="non-scaling-stroke" style="stroke-width:4px;stroke-dasharray:2 12;stroke-linecap:round"/></svg>
  <div class="pc a drop" style="left:0;width:70%;top:6%;aspect-ratio:16/10;transform:rotate(-3deg);--d:1;--fx:-120%;--fy:0%"><div class="f">${im(P[0])}</div>${tag(P[0])}</div>
  <div class="pc a drop" style="right:0;width:40%;top:30%;height:38%;transform:rotate(4deg);--d:3;--fx:130%;--fy:0%;z-index:2"><div class="f k2">${im(P[1])}</div></div>
  <div class="pc a drop" style="left:2%;width:74%;bottom:0;aspect-ratio:16/10;transform:rotate(-2deg);--d:5;--fx:-20%;--fy:160%;z-index:3"><div class="f">${im(P[2])}</div>${tag(P[2])}</div>`,
 mosaic:(P,s)=>`<div class="f a left" style="position:absolute;left:0;width:48.6%;top:4%;height:57%;--d:1">${im(P[0])}${tag(P[0])}</div>
  <div class="f k2 a right" style="position:absolute;right:0;width:48.6%;top:10%;height:57%;--d:2.5">${im(P[1])}${tag(P[1],1)}</div>
  <div class="f a" style="position:absolute;left:0;right:0;bottom:0;height:30.5%;--d:4">${im(P[2])}${tag(P[2])}</div>
  ${P[3]?`<div class="round a pop" style="--d:7;right:4%;width:28%;aspect-ratio:1;top:58.5%">${im(P[3])}</div>`:''}`,
 arches:(P,s)=>`${STK.burst(0)}
  <div class="arch a" style="left:0;width:49%;top:10%;height:70%;--d:1.5;z-index:1">${im(P[0])}</div>
  <div class="arch a" style="right:0;width:49%;top:16%;height:70%;--d:3;z-index:1">${im(P[1])}</div>
  ${P[2]?`<div class="a pop arch-c" style="left:34%;width:32%;aspect-ratio:1;top:62%;--d:4.5;z-index:2">${im(P[2])}</div>`:''}
  ${s.deco!=='none'?`<div style="position:absolute;left:calc(var(--u)*-4);right:calc(var(--u)*-4);bottom:0;height:calc(var(--u)*13);overflow:hidden;z-index:3"><svg class="waves" viewBox="0 0 600 50" preserveAspectRatio="none" style="height:100%" aria-hidden="true">${waveH()}</svg></div>`:''}`,
 band:(P,s)=>{const bt=(esc(s.band||s.title||'')+' · ').repeat(3);return `<div class="f a" style="position:absolute;left:0;right:0;top:3%;height:66%;--d:1">${im(P[0])}</div>
  <div class="band a fade" style="--d:4;top:60%"><div><span>${bt}</span><span>${bt}</span></div></div>
  ${pol(P[1],'right:2%;bottom:0;width:40%;height:38%;transform:rotate(5deg);z-index:4',6,'60%','160%')}
  <div class="eq a fade" style="--d:8;position:absolute;left:3%;bottom:5%;color:var(--pink);height:calc(var(--u)*22)">${[.5,.7,.45,.8,.6,.52,.75].map(t=>`<i style="--t:${t}s"></i>`).join('')}</div>`},
 strips:(P,s)=>{const fr=p=>`<div class="fr">${im(p)}</div>`;const a=P.filter((_,i)=>i%2===0),b=P.filter((_,i)=>i%2===1);return `<div style="position:absolute;inset:0 calc(var(--u)*-4);overflow:hidden">
   <div class="strips a fade" style="--d:0"><div class="strip s1">${a.map(fr).join('')}</div><div class="strip s2">${b.map(fr).join('')}</div></div>
   <div class="fadeb"></div></div>`}};
const NEED={hero:1,duo:2,polaroids:3,grid3:3,postcards:2,quad:3,trail:3,mosaic:3,arches:2,band:1,strips:4,full:1};
B.photos=s=>{const P=s.photos||[];let lay=s.layout&&LAY[s.layout]?s.layout:s.layout==='full'?'full':null;
 if(!lay)lay=P.length>=5?'strips':P.length===4?'quad':P.length===3?'polaroids':P.length===2?'duo':'hero';
 if(P.length<(NEED[lay]||1))lay=P.length>=3?'polaroids':P.length===2?'duo':'hero';
 if(lay==='full')return {c:'mo',bar:'var(--milk)',h:`
 <div class="full">${im(P[0])}</div>
 <div class="cap" style="padding-top:calc(var(--u)*2);color:var(--milk)">${s.month?`<div class="a pop" style="transform:rotate(-5deg)"><span class="pill" style="background:var(--lem);color:var(--ink);font-size:calc(var(--u)*4.4)">${esc(s.month)}</span></div>`:''}<h2>${lines(s.title,2)}</h2></div>
 <div class="stage">
  ${pol(P[1],'left:1%;top:12%;width:30%;height:36%;transform:rotate(-7deg);z-index:2',6,'-160%','0')}
  ${pol(P[2],'right:1%;top:20%;width:40%;height:25%;transform:rotate(6deg);z-index:2',7.5,'160%','0')}
 </div>
 ${s.text?`<p class="p a" style="--d:9;color:var(--milk);padding:0 calc(var(--u)*5.5)">${md(s.text)}</p>`:''}`};
 const deco=s.deco==='snow'?`<div class="snow">${flakes('flake')}</div>`:s.deco==='leaves'?`<div class="leaves" aria-hidden="true">${leavesH()}</div>`:s.deco==='hearts'?`<div class="snow">${flakes('heart')}</div>`:'';
 const stk=s.sticker&&STK[s.sticker]?STK[s.sticker](9):'';
 return {c:'mo',h:`${deco}
 <div class="stage">${lay==='strips'?'':mlab(s.month)}${LAY[lay](P,s)}${stk}${lay==='strips'?mlab(s.month):''}</div>
 ${cap(s.title,s.text,s.cap_delay||(lay==='hero'?3:6))}`}};

/* ---------- ticket (attended / missed) ---------- */
B.ticket=s=>{const st=s.stamp||{};const missed=st.kind!=='attended';
 return {c:'',auto:9500,h:`
 ${s.pill?`<div class="a pop" style="align-self:flex-start;transform:rotate(-5deg)"><span class="pill" style="background:var(--ink);color:var(--milk);font-size:calc(var(--u)*4.4)">${esc(s.pill)}</span></div>`:''}
 <h2 class="a" style="--d:1;color:var(--milk)">${md(s.heading)}</h2>
 <div class="tkw">
  <div class="a drop" style="--d:3;--fy:-160%;--fr:-20deg;width:100%"><div class="tk${st.text?' shk':''}">
   <p class="k">${md(s.venue)}</p>
   <div class="art disp">${md(s.artist)}</div>
   <p class="k" style="font-size:calc(var(--u)*4.5)">${md(s.date_line)}</p>
   <hr>
   <div class="meta"><p class="disp" style="font-size:calc(var(--u)*8)">${md(s.meta)}</p><div class="bc"></div></div>
  </div></div>
  ${st.text?`<div class="nostamp disp${missed?'':' ok'}">${esc(st.text)}${st.sub?`<small>${esc(st.sub)}</small>`:''}</div>`:''}
  ${missed&&st.text?`<div class="zz hand" aria-hidden="true"><b style="--n:0">z</b><b style="--n:1">z</b><b style="--n:2">Z</b></div>`:''}
 </div>
 ${s.after_heading?`<h2 class="late" style="color:var(--lem)">${md(s.after_heading)}</h2>`:''}
 ${s.after_text?`<p class="p late" style="color:var(--milk)">${md(s.after_text)}</p>`:''}`}};

/* ---------- receipt (expenses or manual facts) ---------- */
B.receipt=s=>{const nb=Math.min(9,Math.max(0,s.icons??(isNum(s.value)?Math.min(9,s.value):0)));
 return {c:'',h:`
 <div class="awn"><svg viewBox="0 0 360 64" preserveAspectRatio="none" aria-hidden="true">${Array.from({length:9},(_,i)=>`<path d="M${i*40} 0h40v40a20 20 0 0 1-40 0z" fill="${i%2?'var(--milk)':'var(--tan)'}"/>`).join('')}<path d="M0 0h360v7H0z" fill="var(--ink)"/></svg></div>
 <div style="height:calc(var(--u)*9)"></div>
 <p class="k a">${md(s.kicker)}</p>
 <div style="display:flex;align-items:flex-end;gap:calc(var(--u)*5)"><div class="giant a" style="--d:1;line-height:.8;font-size:calc(var(--u)*${String(V(s.value)).length>4?26:String(V(s.value)).length>2?34:44})"${isNum(s.value)?` data-n="${s.value}"`:''}>${V(s.value)}</div><h2 class="a" style="--d:2;font-size:calc(var(--u)*10.4);color:var(--ink);padding-bottom:calc(var(--u)*1)">${md(s.heading)}</h2></div>
 ${nb?`<div class="bags" aria-hidden="true">${Array.from({length:nb},(_,i)=>`<svg class="a pop" style="--d:${4+i*1.2};--r0:${i%2?12:-12}deg;color:${['var(--cob)','var(--tan)','var(--ink)'][i%3]}" viewBox="0 0 40 46"><path d="M12 15v-4a8 8 0 0 1 16 0v4" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/><path d="M4 15h32l-3 29H7z" fill="currentColor"/></svg>`).join('')}</div>`:''}
 <div class="rcw end"><div class="rc">
  ${s.title?`<p class="tt">${md(s.title)}</p>`:''}
  ${(s.lines||[]).slice(0,6).map(l=>`<div class="li"><span>${md(l.label)}</span><i></i><b>${V(l.value,l.dec)}</b></div>`).join('')}
  ${s.total?`<div class="li" style="margin-top:calc(var(--u)*2)"><span style="font-weight:900">${md(s.total.label)}</span><i></i><b class="tot">${V(s.total.value,s.total.dec)}</b></div>`:''}
  ${s.footer?`<p class="ft hand">${md(s.footer)}</p>`:''}
 </div></div>`}};

/* ---------- ring (percentage) ---------- */
B.ring=s=>{const v=Math.max(0,Math.min(100,+s.value||0));
 return {c:'pod',h:`
 <p class="k a" style="color:var(--milk)">${md(s.kicker)}</p>
 <div class="ringw">
  ${use(s.icon==='heart'?'heart':'moon','mn floaty')}
  ${[[8,10,5],[20,84,4],[88,70,6],[70,4,3]].map(([l,t,w],k)=>`<span class="dec tw" style="left:${l}%;top:${t}%;width:${w}%;animation-delay:${k*.4}s">${use('spark','','fill:var(--milk)')}</span>`).join('')}
  <svg class="rg" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" fill="none" stroke="color-mix(in srgb,var(--milk) 14%,transparent)" stroke-width="9"/><path class="pr" d="M60 8a52 52 0 1 1 0 104 52 52 0 1 1 0-104" fill="none" stroke="var(--tan)" stroke-width="9" stroke-linecap="round" pathLength="100" stroke-dasharray="${v} 100"/></svg>
  <div class="c"><div class="giant"><span data-n="${v}" data-at="600">${N(v)}</span><span style="font-size:.5em"> %</span></div><div class="eq">${[.5,.7,.42,.62,.8].map(t=>`<i style="--t:${t}s"></i>`).join('')}</div></div>
 </div>
 <h2 class="a" style="--d:3;color:var(--milk);font-size:calc(var(--u)*11)">${md(s.heading)}${s.accent?` <span style="color:var(--lem)">${md(s.accent)}</span>`:''}</h2>
 ${s.note?`<p class="p a" style="--d:5;color:var(--milk)">${md(s.note)}</p>`:''}`}};

/* ---------- tv: show / series of the year ---------- */
B.tv=s=>({c:'tvs',h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 <div class="tv a pop" style="--d:3;--r0:4deg">
  <div class="set"><svg class="ant" viewBox="0 0 100 54" aria-hidden="true"><path d="M50 54 18 6M50 54 82 6" stroke="var(--ink)" stroke-width="5" stroke-linecap="round"/><circle cx="18" cy="6" r="5" fill="var(--tan)"/><circle cx="82" cy="6" r="5" fill="var(--tan)"/></svg>
   <div class="scr">${s.photo?`<div class="f" style="position:absolute;inset:0;border-radius:0">${im(s.photo)}</div>`:'<div class="cloud" style="top:22%;--t:10s;--dl:-3s"></div><div class="cloud" style="top:50%;--t:14s;--dl:-9.5s"></div><div class="cloud" style="top:78%;--t:12s;--dl:-6.5s"></div>'}</div>
   <div class="kn"><i></i><i></i><u></u><u></u><u></u></div>
   <i class="leg" style="left:18%"></i><i class="leg" style="right:18%"></i></div>
 </div>
 ${s.note?`<p class="p a" style="--d:6">${md(s.note)}</p>`:''}`});

/* ---------- countdown to the next trip (live) ---------- */
B.countdown=s=>{const n=Math.max(0,daysBetween(today,dparse(s.date)));
 const eif=`<svg class="eif" viewBox="-4 -6 128 256" aria-hidden="true">${['M60 8C58 90 46 176 12 244','M60 8c2 82 14 168 48 236','M34 244q26-60 52 0','M27 204h66','M40 152h40','M49 98h22','M51 98l14 54M69 98 55 152','M44 152l40 52M76 152 36 204','M60 8V-2'].map((d,i)=>`<path class="draw" pathLength="1" d="${d}" style="--d:${3+i*1.6};--dd:1.1s"/>`).join('')}</svg>`;
 const plane=`<svg class="plane" viewBox="0 0 200 140" aria-hidden="true"><path class="rt2 draw" pathLength="1" d="M8 128C40 60 120 120 150 40" style="--d:3;--dd:1.6s;stroke-dasharray:none"/><g class="a pop" style="--d:8;transform-origin:150px 40px"><path d="M150 40l-24 6 8 6-10 14 6 2 14-12 6 8z" fill="currentColor" transform="rotate(-20 150 40)"/></g></svg>`;
 return {c:'cdn',h:`
 <p class="k a" style="color:var(--milk)">${md(s.kicker)}</p>
 <h2 class="a" style="--d:1">${md(s.heading)}</h2>
 <div class="word ser a" data-fit style="--d:2">${esc(s.word)}</div>
 ${s.pill?`<div class="a pop" style="--d:5;align-self:flex-start;transform:rotate(-4deg)"><span class="pill" style="background:var(--pink);color:var(--cob);font-size:calc(var(--u)*5.6)">${esc(s.pill)}</span></div>`:''}
 ${s.icon==='eiffel'?eif:plane}
 ${[[58,20,8,0],[84,34,5,.5],[66,44,4,1],[90,14,6,.8]].map(([l,t,w,dl])=>`<span class="dec tw" style="left:${l}%;top:${t}%;width:${w}%;animation-delay:${dl}s">${use('spark','spk','position:static;width:100%')}</span>`).join('')}
 <div class="cd end a pop" style="--d:9;--r0:3deg"><div class="giant" data-n="${n}" data-at="1300">${N(n)}</div><p class="p"><b>${esc(n===1?UI.day:UI.days)}</b> ${md(s.text)}</p></div>`}};

/* ---------- words cloud ---------- */
B.words=s=>{const ws=(s.words||[]).slice(0,18);const mx=Math.max(...ws.map(w=>+w[1]),1);
 return {c:'',h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2>${lines(s.heading,1)}</h2>
 <div class="cloudw">${ws.map((w,i)=>`<span class="a pop" style="--d:${3+i*.6};--r0:${i%2?8:-8}deg;font-size:calc(var(--u)*${(5+12*Math.sqrt(+w[1]/mx)).toFixed(1)})">${esc(w[0])}${s.counts!==false?`<small>${N(w[1])}</small>`:''}</span>`).join('')}</div>
 ${s.note?`<p class="p a end" style="--d:16">${md(s.note)}</p>`:''}`}};

/* ---------- fact: one big manual number with a sticker ---------- */
B.fact=s=>({c:'fact',h:`
 <p class="k a">${md(s.kicker)}</p>
 <div class="giant a" style="--d:1"${isNum(s.value)?` data-n="${s.value}"${s.dec?` data-d="${s.dec}"`:''}`:''}>${V(s.value,s.dec)}</div>
 <h2>${lines(s.heading,2)}</h2>
 ${s.sticker?`<div class="stkr a pop" style="--d:6"><div class="spin" style="--sp:36s">${use('burst')}</div><span class="hand">${md(s.sticker)}</span></div>`:''}
 ${s.text?`<p class="p end a" style="--d:8">${md(s.text)}</p>`:''}`});

/* ---------- text: catch-all ---------- */
B.text=s=>({c:'txts',h:`
 <p class="k a">${md(s.kicker)}</p>
 <h2 class="big">${lines(s.heading,1)}</h2>
 ${s.text?`<p class="p a" style="--d:4">${md(s.text)}</p>`:''}
 ${s.photo?`<div class="f a grow" style="--d:5">${im(s.photo)}</div>`:''}
 ${use('heart','dec floaty','width:22%;right:6%;bottom:8%;fill:var(--ac)')}`});

/* ---------- final ---------- */
B.final=s=>{let n=0;const words=t=>String(t||'').split(' ').map(w=>`<span class="w" style="--n:${n++}">${md(w)}</span>`).join(' ');
 const h=words(s.heading),acc=s.accent?` <span class="w ser" style="--n:${n++}">${esc(s.accent)}</span>`:'',txt=words(s.text);
 return {c:'fin',auto:0,bar:'var(--milk)',h:`
 ${s.photo?`<div class="bgp">${im(s.photo)}</div>`:''}
 <div class="leaves" aria-hidden="true">${leavesH()}</div>
 <div class="txt">
  <h2>${h}${acc}</h2>
  ${s.text?`<p class="p">${txt}</p>`:''}
  ${s.signature?`<p class="sig hand a" style="--d:${n+12}">${esc(s.signature)}</p>`:''}
  ${s.song!==false?songChip(n+14):''}
  <button class="cta a" style="--d:${n+16}" data-restart>${esc(s.button||UI.again)}</button>
 </div>`}};

const DEF_BG={intro:'tan',chat:'cob',counter:'lem',bignum:'ink',versus:'pink',months:'tan',streak:'cob',weekdays:'lem',clock:'ink',phrases:'pink',awards:'cob',emoji:'milk',quiz:'tan',map:'ink',photos:'cob',ticket:'cob',receipt:'pink',ring:'ink',tv:'lem',countdown:'cob',words:'lem',fact:'pink',text:'milk',final:'ink'};
const S=W.stories.filter(s=>B[s.type]).map(s=>{const r=B[s.type](s);const bg=s.bg||DEF_BG[s.type]||'ink';r.c=(s.type==='final'?'':'t-'+bg+' ')+r.c;if(s.auto!=null)r.auto=s.auto;r.type=s.type;return r});
