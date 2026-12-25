'use strict';
const $=id=>document.getElementById(id),wall=location.search.includes('board=1')
const labels=['CYAN','CORAL'],keys=['F','J'],time=()=>performance.now()
let state='home',mode=2,course,round,due=0,shown=0,botsAt,players,ctx,enabled=false,backAt=0,last=-1
const seed=()=>({score:0,times:[],faults:0,holds:0,used:false,note:'READY'})
const day=()=>new Date().toLocaleDateString('sv-SE')
const key='jetfeint-daily-v1'
let temp=[],persist=true
function scores(){
 try{const s=JSON.parse(localStorage.getItem(key));return s?.day===day()&&Array.isArray(s.rows)?s.rows:[]}
 catch{return temp}
}
function publish(){
 const rows=persist?scores():temp
 players.slice(0,mode).forEach((p,i)=>{
  if(!p.times.length)return
  rows.push({pilot:labels[i],score:p.score,ms:median(p),id:new Date().toTimeString().slice(0,8)})
 })
 temp=rows.sort((a,b)=>b.score-a.score||a.ms-b.ms).slice(0,8)
 try{localStorage.setItem(key,JSON.stringify({day:day(),rows:temp}))}catch{persist=false}
 board()
}
function board(){
 const rows=persist?scores():temp
 $('record').textContent='Local best  /  '+(rows[0]?.score??'—')+(persist?'':' • session only')
 if(!wall)return
 $('leaders').replaceChildren()
 const title=document.createElement('div');title.className='bar';title.textContent='LOCAL TOP 8   /   '+day()+'   /   MEDIAN RESPONSE + SCORE';$('leaders').append(title)
 rows.forEach((r,i)=>{
  const el=document.createElement('div');el.className='rank'
  for(const item of ['#'+(i+1),r.pilot+' '+r.id,r.ms+' ms',r.score]){const col=document.createElement('b');col.textContent=item;el.append(col)}
  $('leaders').append(el)
 })
 if(!rows.length)$('leaders').insertAdjacentHTML('beforeend','<h2 style="padding:24px">Waiting for the first finish…</h2>')
}
function median(p){const a=p.times.slice().sort((x,y)=>x-y),m=a.length>>1;return a.length?Math.round((a[m]+a[(a.length-1)>>1])/2):null}
function fx(good){
 if(!enabled||!ctx)return
 const o=ctx.createOscillator(),v=ctx.createGain(),t=ctx.currentTime
 o.type=good?'sine':'triangle';o.frequency.setValueAtTime(good?560:130,t);o.frequency.exponentialRampToValueAtTime(good?990:50,t+.09)
 v.gain.setValueAtTime(.085,t);v.gain.exponentialRampToValueAtTime(.0001,t+.13);o.connect(v).connect(ctx.destination);o.start();o.stop(t+.14)
}
$('sound').onclick=()=>{ctx??=new AudioContext();ctx.resume();enabled=!enabled;$('sound').textContent=enabled?'Audio on':'Audio off';fx(true)}
function pad(i){
 const p=players[i],el=$('p'+i),bot=mode===1&&i===1
 el.setAttribute('aria-label',labels[i]+' '+(bot?'CPU':keys[i]))
 if(!el.firstChild)el.innerHTML='<div class="row"><span class="tag"></span><kbd></kbd></div><div class="track"><svg viewBox="0 0 88 48" class="ship"><path fill="currentColor" opacity=".45" d="M0 22L41 15V33L0 26L23 24Z"/><path fill="currentColor" d="M17 2L55 13L86 24L55 35L17 46L33 29L22 24L33 19Z"/><path fill="#fff" d="M30 24L58 18L83 24L58 30Z"/><path fill="#0f1939" d="M43 24L57 20L68 24L57 28Z"/></svg></div><span class="points"></span><div class="status"></div><small></small>'
 const find=s=>el.querySelector(s)
 find('kbd').textContent=bot?'CPU':keys[i]
 find('.tag').textContent=labels[i]
 find('.points').textContent=p.score
 find('.status').textContent=p.note
 find('small').textContent=state==='end'?(median(p)??'—')+' ms / '+p.faults+' faults':p.times.length+' hits / '+p.holds+' holds'
 const ship=find('.ship');ship.style.left='calc((100% - '+(innerWidth<=650?45:68)+'px) * '+Math.max(0,p.score/7500)+')'
 el.classList.toggle('lit',p.used)
}
function screen(top,head,desc,buttons='',theme=''){
 $('signal').className=theme
 $('signal').innerHTML='<small>'+top+'</small><h1>'+head+'</h1><p>'+desc+'</p>'+buttons
}
function home(){
 state='home';players=[seed(),seed()];mode=2;round=0
 $('stage').textContent='REFLEX DUEL';$('timer').textContent='12 SIGNALS / 29 S';$('meter').style.width='0%'
 screen('LOCAL ARCADE   /   ONE KEY EACH','Beat the feint','<b class="go">➜ GO</b> Press fast.　<b class="stop">✕ HOLD</b> Do nothing.','<nav><button class="main" id="duel">2 players</button><button id="solo">Solo vs CPU</button></nav>')
 $('duel').onclick=()=>start(2);$('solo').onclick=()=>start(1)
 $('p0').disabled=$('p1').disabled=false
 pad(0);pad(1);board()
}
function start(n){
 mode=n;players=[seed(),seed()];round=0
 let pick=Math.floor(Math.random()*CARDS.length);if(pick===last)pick=(pick+1)%CARDS.length
 const delays=CARDS[pick].map(([d])=>d)
 for(let i=delays.length-1;i>0;i--){
  const j=Math.floor(Math.random()*(i+1));[delays[i],delays[j]]=[delays[j],delays[i]]
 }
 course=CARDS[pick].map(([,go],i)=>[delays[i],go]);last=pick
 $('p1').disabled=n===1;state='brief';due=time()+1800
 screen('FIRST SIGNAL SOON',n===1?'F vs CPU':'F vs J','Press your key or tap your ship on GO only.')
 $('stage').textContent=n===1?'SOLO / CPU':'LOCAL DUEL';$('timer').textContent='GET READY'
 pad(0);pad(1)
}
function wait(t){
 state='wait';due=t+course[round][0]
 $('timer').textContent='SIGNAL '+(round+1)+' / 12';$('meter').style.width=round/12*100+'%'
 players.forEach((p,i)=>{p.used=false;p.note='ARMED';pad(i)})
 screen('WATCH THE CENTER','···','Wait for the signal')
}
function reveal(t){
 state='cue';shown=t;due=t+800
 const go=course[round][1]
 botsAt=go?(Math.random()<.06?Infinity:t+270+Math.random()*240):(Math.random()<.13?t+350:Infinity)
 screen('SIGNAL '+(round+1),go?'<span class="go">➜ GO</span>':'<span class="stop">✕ HOLD</span>',go?'Press now':'Hands off', '',go?'green':'red')
}
function press(i,now=time()){
 const p=players[i]
 if(p.used||!['wait','cue'].includes(state)||state==='cue'&&now>=due)return
 p.used=true
 const ms=Math.max(0,Math.round(now-shown))
 if(state==='wait'||!course[round][1]||ms<100){
  p.faults++;p.score-=250;p.note=(state==='wait'||course[round][1]?'EARLY':'FALSE')+' −250';fx(false)
 }else{
  const pts=900-ms;p.times.push(ms);p.score+=pts;p.note=ms+' ms / +'+pts;fx(true)
 }
 pad(i)
}
function finish(){
 state='end';backAt=time()+12000;$('meter').style.width='100%';$('timer').textContent='FINISH'
 const diff=players[0].score-players[1].score
 players.forEach((p,i)=>{p.used=false;p.note=p.times.length+' / 9 hits';pad(i)})
 screen('FINAL SCORE  /  MEDIAN BELOW',diff===0?'Draw':diff>0?'Cyan wins':mode===1?'CPU wins':'Coral wins','<span id="back">Next players in 12 s</span>','<nav><button id="again" class="main">Rematch</button><button id="next">New players</button></nav>')
 $('again').onclick=()=>start(mode);$('next').onclick=home;publish()
}
function tick(t){
 if(state==='end'){
  if(t>=backAt)return home()
  $('back').textContent='Next players in '+Math.ceil((backAt-t)/1000)+' s';return
 }
 if(state==='cue'&&mode===1&&t>=botsAt&&!players[1].used)press(1,botsAt)
 if(t<due)return
 if(state==='brief')wait(t)
 else if(state==='wait')reveal(t)
 else if(state==='cue'){
  players.forEach((p,i)=>{
   if(!p.used){
    if(course[round][1]){p.note='MISSED';p.faults++}
    else{p.score+=100;p.holds++;p.note='HOLD +100'}
    pad(i)
   }
  })
  state='gap';due=t+300;screen('SIGNAL CLOSED','·','')
 }else if(state==='gap'){
  round++;if(round===12)finish();else wait(t)
 }
}
function sky(){
 const c=$('sky'),g=c.getContext('2d'),w=c.width=innerWidth,h=c.height=innerHeight
 const grad=g.createLinearGradient(0,0,0,h);grad.addColorStop(0,'#06091b');grad.addColorStop(.56,'#22245a');grad.addColorStop(1,'#080c1c');g.fillStyle=grad;g.fillRect(0,0,w,h)
 for(let i=0;i<180;i++){g.fillStyle='#bcdcff77';g.fillRect((i*7127%1201)*w/1201,(i*3137%773)*h/1300,i%3?1:2,1)}
 g.strokeStyle='#626cff38';g.beginPath()
 for(let i=-25;i<=25;i++){g.moveTo(w/2+i*23,h*.56);g.lineTo(w/2+i*140,h)}
 for(let i=0;i<18;i++){const y=h*(.56+.44*(i/18)**2);g.moveTo(0,y);g.lineTo(w,y)}
 g.stroke()
}
sky();addEventListener('resize',sky)
if(wall){
 $('game').hidden=true;$('leaders').hidden=false;$('board').hidden=$('reset').hidden=$('sound').hidden=true
 $('help').textContent='Booth standings • human pilots only';board();addEventListener('storage',board);setInterval(board,5000)
}else{
 $('reset').onclick=home
 for(let i=0;i<2;i++)$('p'+i).onpointerdown=e=>{e.preventDefault();if(i<mode)press(i)}
 addEventListener('keydown',e=>{
  if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return
  const i=['KeyF','KeyJ'].indexOf(e.code)
  if(i>=0&&i<mode)press(i)
  if(e.code==='Escape')home()
 })
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&state!=='home')home()})
 home();requestAnimationFrame(function loop(t){tick(t);requestAnimationFrame(loop)})
}
