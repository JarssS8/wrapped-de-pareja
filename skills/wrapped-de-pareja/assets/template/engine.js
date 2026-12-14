/* ---------- story engine: tap right/left, hold to pause, bars, auto-advance ---------- */
const box=document.getElementById('stories'),bars=document.getElementById('bars'),app=document.getElementById('app'),live=document.getElementById('live');
box.innerHTML=S.map((s,i)=>`<section class="s ${s.c}" aria-hidden="true" aria-label="${esc(UI.story_of.replace('{i}',i+1).replace('{n}',S.length))}">${s.h}</section>`).join('');
bars.innerHTML=S.map(()=>'<i><b></b></i>').join('');
document.getElementById('prev').textContent=UI.prev;document.getElementById('next').textContent=UI.next;
const secs=[...box.children],bs=[...bars.children].map(b=>b.firstChild);
let cur=-1,el=0,stepK=-1,held=false,kbPause=false,swallow=false,outT=0,holdT=0,counts=[],last=performance.now();
const DEF_AUTO=W.auto_ms||8000;
const hyd=i=>{for(let k=i-1;k<=i+2;k++){const s=secs[k];if(s)s.querySelectorAll('img[data-src]').forEach(m=>{m.src=m.dataset.src;m.removeAttribute('data-src')})}};
const fmt=(v,c)=>c.d?D(v,c.d):N(v);
function go(i){
 if(i<0||i>=S.length||i===cur)return;
 const prev=cur,s=S[i],sec=secs[i];
 box.dataset.dir=prev<0?'':i>prev?'f':'b';
 secs.forEach(x=>x.classList.remove('out'));clearTimeout(outT);
 if(prev>=0){const p=secs[prev];p.classList.remove('on');p.setAttribute('aria-hidden','true');if(!RM){p.classList.add('out');outT=setTimeout(()=>p.classList.remove('out'),520)}}
 cur=i;el=0;stepK=-1;kbPause=false;app.classList.remove('hold');
 hyd(i);fit(sec);sec.classList.add('on');sec.removeAttribute('aria-hidden');
 bars.style.color=s.bar||getComputedStyle(sec).color;
 bs.forEach((b,k)=>{b.parentNode.classList.toggle('done',k<i);b.style.transform=''});
 counts=[...sec.querySelectorAll('[data-n]')].map(e=>({e,n:+e.dataset.n,d:+(e.dataset.d||0),at:+(e.dataset.at||380),done:false}));
 counts.forEach(c=>{c.e.textContent=fmt(RM?c.n:0,c);c.done=RM});
 if(s.enter)s.enter(sec);
 if(s.steps){stepK=0;s.step(0,sec)}
 live.textContent=UI.story_of.replace('{i}',i+1).replace('{n}',S.length);
}
function next(){const s=S[cur];if(s.steps&&stepK<s.steps-1){el=(stepK+1)*s.sd;return}go(cur+1)}
function back(){const s=S[cur];if(s.steps&&stepK>0){el=(stepK-1)*s.sd;return}go(cur-1)}
function tick(now){
 const dt=Math.min(80,now-last);last=now;const s=S[cur],sec=secs[cur];
 if(s&&!held&&!kbPause&&!document.hidden){
  el+=dt;
  for(const c of counts){if(c.done)continue;const k=Math.min(1,Math.max(0,(el-c.at)/1300));c.e.textContent=fmt(c.n*(1-(1-k)**4),c);if(k>=1)c.done=true}
  if(s.frame)s.frame(el,sec);
  if(s.steps){const k=Math.min(s.steps-1,Math.floor(el/s.sd));if(k!==stepK){stepK=k;s.step(k,sec)}}
  if(s.auto!==0){const T=s.steps?s.steps*s.sd:(s.auto||DEF_AUTO);bs[cur].style.transform=`scaleX(${Math.min(1,el/T)})`;if(el>=T)go(cur+1)}
 }
 requestAnimationFrame(tick)}

/* ---------- quiz ---------- */
function quizStart(st,sec){const q=st.q||(st.q={i:0,score:0,T:0,qq:sec.querySelector('.q'),res:sec.querySelector('.res'),b:[...sec.querySelectorAll('.opts button')],pips:[...sec.querySelectorAll('.pips i')]});
 if(!q.wired){q.wired=true;q.b.forEach(b=>b.addEventListener('click',()=>{if(b.disabled)return;const Q=st.qs[q.i],ok=b.dataset.a===Q.answer;if(ok)q.score++;
  q.b.forEach(x=>{x.disabled=true;x.classList.add(x.dataset.a===Q.answer?'ok':'no')});q.pips[q.i].classList.remove('cur');q.pips[q.i].classList.add(ok?'ok':'ko');
  q.res.innerHTML=`<b>${esc(ok?UI.correct:UI.wrong)}</b>${md(Q.explain||'')}`;q.T=setTimeout(()=>show(q.i+1),2100)}))}
 const show=i=>{clearTimeout(q.T);q.i=i;const n=st.qs.length;
  if(i===0){q.score=0;q.pips.forEach(p=>p.className='');sec.classList.remove('done')}
  if(i>=n){const m=st.msgs,full=q.score===n,good=q.score>=n-1;sec.querySelector('.qsc').textContent=q.score;
   sec.querySelector('.qmsg').textContent=full?(m.full||UI.quiz_full):good?(m.good||UI.quiz_good):(m.bad||UI.quiz_bad);
   sec.querySelector('.qsub').innerHTML=md(full?(m.sub_full||''):(m.sub_bad||''));sec.classList.add('done');if(good)burst(sec,40);return}
  q.res.innerHTML='';q.b.forEach(b=>{b.classList.remove('ok','no');b.disabled=false});q.pips.forEach((p,k)=>p.classList.toggle('cur',k===i));q.qq.textContent=st.qs[i].q};
 show(0)}

/* ---------- optional original background music (WebAudio, generated in-page) ---------- */
const MUS={on:false,ctx:null,muted:false,btn:document.getElementById('mute')};
function musicStart(){if(!W.music||!W.music.synth||MUS.on)return;const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return;
 const c=MUS.ctx=new AC(),out=c.createGain();out.gain.value=0;out.connect(c.destination);MUS.out=out;MUS.on=true;
 out.gain.linearRampToValueAtTime(W.music.volume||.16,c.currentTime+2.5);
 const lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.value=2200;lp.connect(out);
 const dl=c.createDelay();dl.delayTime.value=.33;const fb=c.createGain();fb.gain.value=.28;dl.connect(fb);fb.connect(dl);dl.connect(lp);
 const bpm=W.music.bpm||84,beat=60/bpm,root=W.music.root||57; // A3
 const prog=W.music.progression||[[0,4,7,11],[-3,0,4,7],[-7,-3,0,4],[-5,-1,2,7]]; // Imaj7 vi7 IV V
 const hz=m=>440*Math.pow(2,(m-69)/12);
 const note=(m,t,d,type,v,dest)=>{const o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.value=hz(m);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+Math.min(.04,d/4));g.gain.exponentialRampToValueAtTime(.0008,t+d);o.connect(g);g.connect(dest||lp);o.start(t);o.stop(t+d+.05)};
 let bar=0,nt=c.currentTime+.1;const arp=[0,1,2,3,2,1,2,3];
 MUS.timer=setInterval(()=>{while(nt<c.currentTime+.6){const ch=prog[bar%prog.length];
   ch.forEach(iv=>note(root+iv,nt,beat*4.2,'sine',.05));note(root-12+ch[0],nt,beat*2,'triangle',.09);note(root-12+ch[0],nt+beat*2,beat*2,'triangle',.07);
   arp.forEach((k,j)=>{const m=root+12+ch[k%ch.length];note(m,nt+j*beat/2,beat*.9,'triangle',.035,j%2?dl:lp)});
   nt+=beat*4;bar++}},200);
 MUS.btn.classList.add('show')}
function musicMute(){if(!MUS.on)return;MUS.muted=!MUS.muted;MUS.btn.classList.toggle('muted',MUS.muted);MUS.btn.setAttribute('aria-label',MUS.muted?UI.sound_on:UI.sound_off);
 MUS.muted?MUS.ctx.suspend():MUS.ctx.resume()}
document.addEventListener('visibilitychange',()=>{if(MUS.on&&!MUS.muted)document.hidden?MUS.ctx.suspend():MUS.ctx.resume()});
if(MUS.btn)MUS.btn.setAttribute('aria-label',UI.sound_off);

/* ---------- input ---------- */
const endHold=()=>{clearTimeout(holdT);if(held){held=false;if(!kbPause)app.classList.remove('hold');swallow=true;setTimeout(()=>swallow=false,80)}};
app.addEventListener('pointerdown',e=>{musicStart();if(e.target.closest('button,a'))return;clearTimeout(holdT);holdT=setTimeout(()=>{held=true;app.classList.add('hold')},260)});
['pointerup','pointercancel','pointerleave'].forEach(t=>app.addEventListener(t,endHold));
app.addEventListener('contextmenu',e=>e.preventDefault());
app.addEventListener('click',e=>{
 if(e.target.closest('a'))return;
 const b=e.target.closest('button');
 if(b){if(b.id==='mute')musicMute();else if(b.hasAttribute('data-go')||b.hasAttribute('data-next'))go(cur+1);else if(b.hasAttribute('data-restart'))go(0);else if(b.id==='prev')back();else if(b.id==='next')next();return}
 if(swallow)return;
 const r=app.getBoundingClientRect();(e.clientX-r.left)<r.width*.3?back():next()});
addEventListener('keydown',e=>{musicStart();if(e.key==='ArrowRight'){e.preventDefault();next()}else if(e.key==='ArrowLeft'){e.preventDefault();back()}else if(e.key===' '&&!(e.target.closest&&e.target.closest('button,a'))){e.preventDefault();kbPause=!kbPause;app.classList.toggle('hold',kbPause)}});
/* test hook used by scripts/screenshot.py: jump to a story / render a frame at time t */
window.WRAPPED_TEST={go,index:()=>cur,seekEnd:()=>{const s=S[cur];if(s&&s.frame){const T=s.auto||DEF_AUTO;el=Math.max(el,T-450)}}};
let fitT=0;addEventListener('resize',()=>{clearTimeout(fitT);fitT=setTimeout(fit,120)});
try{document.fonts.ready.then(()=>fit());document.fonts.addEventListener('loadingdone',()=>fit())}catch(e){}
let started=false;const start=()=>{if(started)return;started=true;fit();go(0);last=performance.now();requestAnimationFrame(tick)};
hyd(0);setTimeout(start,1400);
try{Promise.all(['900 1em '+W.fonts.display,'italic 800 1em '+W.fonts.serif,'700 1em '+W.fonts.hand].map(f=>document.fonts.load(f))).then(start,start)}catch(e){start()}
