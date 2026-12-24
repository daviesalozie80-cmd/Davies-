// Chelsea video, cold open and chapter 1 card (0 to 32 s). Uses the brand drawing kit in brand/beyond-row-z/video-style/scene.js.
// Times are the word times in voiceover/01-chelsea-owner-voice-timings.json.
const I={};let CLIP={};
const RATE=136404000/525600/60; // last year's interest, pounds per second
const need=t=>{const n=[];if(t<3.75)n.push(['money',1+Math.min(119,Math.floor(t*30))]);if(t>24.2&&t<26.7)n.push(['fans',1+Math.min(FANS-1,Math.floor((t-24.2)*30))]);return n};
const cover=(im,x,y,w,h,z=1,px=0,py=0)=>{const s=Math.max(w/im.width,h/im.height)*z,iw=im.width*s,ih=im.height*s;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.drawImage(im,x+(w-iw)/2+px*(iw-w)/2,y+(h-ih)/2+py*(ih-h)/2,iw,ih);g.restore()};
const tape=(x,y,r)=>at(x,y,r,1,()=>{g.fillStyle='rgba(226,200,140,.85)';g.fillRect(-70,-20,140,40)});
const shadow=(b,o,a=.42)=>{g.shadowColor=`rgba(50,15,0,${a})`;g.shadowBlur=b;g.shadowOffsetY=o};
// a printed photo with tape, dropping on the paper
function print(im,x,y,w,h,rot,t,t0,cr,o={}){const a=out(p(t,t0,t0+.38));if(a<=0)return;g.save();g.globalAlpha*=cl(a*2);at(x,y+(1-a)*-120,rot+(1-a)*.16,1+(1-a)*.5,()=>{const m=16,b=o.name?74:44;g.save();shadow(34,16);g.fillStyle='#fff';g.fillRect(-w/2-m,-h/2-m,w+2*m,h+m+b);g.restore();
  g.save();if(o.gray)g.filter=`grayscale(${o.gray}) contrast(${1+o.gray*.08}) brightness(${1-o.gray*.16})`;cover(im,-w/2,-h/2,w,h,(o.z||1)+.03*p(t,t0,t0+5),o.px||0,o.py||0);g.restore();
  if(o.name)T(o.name,0,h/2+37,31,ARC,K,'center');T(cr,o.name?0:w/2,h/2+(o.name?62:28),16,ARC,'#6E5247',o.name?'center':'right');tape(0,-h/2-m+2,.03)});g.restore()}
// the running interest counter: a stub in the corner that comes forward once
function meter(t){const a=back(p(t,.5,1))*(1-io(p(t,9.3,9.7))*(1-out(p(t,11.5,11.9))));if(a<=0.01)return;const z=io(p(t,14.35,15.05))*(1-io(p(t,18.95,19.6)));
  const x=212+(960-212)*z,y=946+(400-946)*z+(1-a)*300,s=1+z*2.05;at(x,y,-.02*(1-z),s,()=>{const w=352,h=176;g.save();shadow(18,8,.45);g.fillStyle=R;g.beginPath();g.moveTo(-w/2,-h/2);g.lineTo(w/2,-h/2);g.lineTo(w/2,-16);g.arc(w/2,0,16,-Math.PI/2,Math.PI/2,true);g.lineTo(w/2,h/2);g.lineTo(-w/2,h/2);g.lineTo(-w/2,16);g.arc(-w/2,0,16,Math.PI/2,-Math.PI/2,true);g.closePath();g.fill();g.restore();
    T('INTEREST SINCE 0:00',0,-51,23,ARC,C,'center',1);const v='£'+(t*RATE).toFixed(2);g.font=`66px ${ARC}`;const dw=38;const tot=[...v].reduce((q,c)=>q+(c=='.'?18:dw),0);let cx=-tot/2;for(const c of v){const q=c=='.'?18:dw;T(c,cx+q/2,25,66,ARC,'#fff','center');cx+=q}
    T("AT LAST YEAR'S RATE",0,62,19,ARC,C,'center',1)})}
const LIST=['SHARES IN THE CLUB HOLDINGS','BANK ACCOUNTS','MONEY OWED BETWEEN COMPANIES','ALL OTHER COMPANY ASSETS'];
function list(t,t0,times,hl){const a=out(p(t,t0,t0+.4));if(a<=0)return;
  at(1010,600+(1-a)*900,.055,.86,()=>{g.save();shadow(34,16);g.fillStyle='#fff';g.fillRect(-470,-660,940,1330);g.restore();g.drawImage(I.p44,-470,-660,940,1330)});
  at(640,455+(1-a)*900,-.018,1,()=>{g.save();shadow(44,20);g.fillStyle='#FFFaf0';g.fillRect(-540,-385,1080,740);g.restore();g.fillStyle=R;g.fillRect(-540,-385,1080,14);
    const s='WHAT THE LENDERS CAN COME FOR',n=Math.floor(s.length*p(t,t0+.25,t0+1.05));T(s.slice(0,n),-490,-285,52,ARC,R);g.fillStyle=K;g.fillRect(-490,-255,980*out(p(t,t0+.5,t0+1.1)),4);
    LIST.forEach((s,i)=>{const q=out(p(t,times[i],times[i]+.22));if(q<=0)return;const y=-165+i*112;if(i==0&&hl){g.fillStyle='rgba(255,208,60,.85)';g.fillRect(-412,y-46,755*io(p(t,hl,hl+.65)),64)}g.save();g.globalAlpha=q;g.strokeStyle=K;g.lineWidth=5;g.strokeRect(-488,y-38,42,42);T(s,-400+(1-q)*40,y,42,ARC,K);g.restore();const c=p(t,times[i]+.12,times[i]+.3);if(c>0){g.strokeStyle=R;g.lineWidth=9;g.lineCap='round';g.beginPath();g.moveTo(-480,y-20);g.lineTo(-480+14*cl(c*2),y-20+16*cl(c*2));if(c>.5)g.lineTo(-466+34*(c-.5)*2,y-4-42*(c-.5)*2);g.stroke();g.lineCap='butt'}});
    T('SOURCE: 22 HOLDCO LTD ACCOUNTS TO JUNE 2025, PAGE 44',-490,320,23,ARC,'#6E5247')})}
const paper=()=>g.drawImage(paperCv,0,0),red=()=>{g.drawImage(redCv,0,0);redSeats(0)};
const coin=(x,y,k=1)=>{g.fillStyle='#8A6420';g.beginPath();g.ellipse(x,y+9*k,46*k,15*k,0,0,7);g.fill();g.fillRect(x-46*k,y,92*k,9*k);g.fillStyle='#E0B24A';g.beginPath();g.ellipse(x,y,46*k,15*k,0,0,7);g.fill();g.strokeStyle='#F6DC93';g.lineWidth=2.5*k;g.beginPath();g.ellipse(x,y,35*k,10.5*k,0,0,7);g.stroke()};
function money(t){cover(CLIP.money,0,0,W,H,1.04+.05*t/3.5);g.fillStyle='rgba(60,4,12,.42)';g.fillRect(0,0,W,H);
  rise('IF',960,290,130,ARC,C,t,.12,'center');g.save();shadow(30,8,.7);rise('£1.6 BILLION',960,560,225,BEV,'#fff',t,1.12,'center');g.restore();
  at(960,0,0,1,()=>{const s="ISN'T PAID BACK";g.font=`96px ${ARC}`;const w=g.measureText(s).width+77;label(s,-w/2,660,96,C,R,t,2.55)})}
function sign(t){const z=io(p(t,9.3,9.95));print(I.sign,1470,720,740,330,.035,t,6.95,'PHOTO: BOAVENTURAVINICIUS, CC BY 4.0',{px:.75});if(t>8.3)stamp('ON THE LIST',1500,945,72,-.07,R,t,8.38);
  if(z>0){const w=740+(W-740)*z,h=330+(H-330)*z;at(1470+(960-1470)*z,720+(540-720)*z,.035*(1-z),1,()=>cover(I.sign,-w/2,-h/2,w,h,1.03+.05*p(t,9.3,12),.75+.25*z));
    if(z==1){const v=g.createLinearGradient(0,500,0,H);v.addColorStop(0,'rgba(20,5,0,0)');v.addColorStop(1,'rgba(20,5,0,.7)');g.fillStyle=v;g.fillRect(0,0,W,H);T('PHOTO: BOAVENTURAVINICIUS, CC BY 4.0',1890,1052,18,ARC,'#fff','right')}
    stamp("DIDN'T BORROW IT",880,270,122,-.05,R,t,10.4)}}
function tower(t){const up=io(p(t,11.75,12.6)),dy=-640+up*640;g.save();g.translate(0,dy);
  g.strokeStyle=K;g.lineWidth=10;g.beginPath();g.moveTo(960,835);g.lineTo(960,1010);g.stroke();
  at(960,1230,0,1.25,()=>ground(0,0));label('THE FOOTBALL CLUB',1360,1230,46,R,C,t,11.4);
  folder(700,560,-.05,1.35,'22 HOLDCO');folder(1220,560,.04,1.35,'BLUECO 22');
  for(let i=0;i<14;i++){const u=(t-12)*1.15-i*.13;if(u>0&&u<1){const L=i%2,x=(L?1220:700)+(1-u)*(L?420:-420),y=-60+u*470;note(x,y,Math.sin(u*7+i)*.5,1.15,cl(Math.min(u,1-u)*10))}}
  label('THE COMPANIES ABOVE',628,745,58,K,C,t,12.3);g.restore();
  if(t>12.7)stamp('THEY BORROWED IT',960,240,104,-.05,R,t,12.95)}
let darkCv;function dark(){if(!darkCv){darkCv=document.createElement('canvas');darkCv.width=W;darkCv.height=H;const q=darkCv.getContext('2d');q.fillStyle='#1d0d0c';q.fillRect(0,0,W,H);const v=q.createRadialGradient(960,430,60,960,430,1050);v.addColorStop(0,'rgba(150,70,40,.75)');v.addColorStop(1,'rgba(20,5,5,0)');q.fillStyle=v;q.fillRect(0,0,W,H)}g.drawImage(darkCv,0,0)}
function cost(t){dark();const n=Math.floor(t*RATE*io(p(t,14.7,17.1)));for(let i=0;i<n;i++){const s=i%15,k=Math.floor(i/15);coin(148+s*116,960-k*24)}
  g.globalAlpha=p(t,17.3,17.6);T('ONE COIN = £1',960,1042,34,ARC,C,'center',2);g.globalAlpha=1;
  const k=back(p(t,17.4,17.8));if(k>0)at(960,765,0,k,()=>{T('MORE THAN £70 ALREADY',0,0,74,BEV,'#fff','center')})}
function missing(t){list(t,19.25,[19.4,19.45,19.5,19.55],0);print(I.seats,1480,350,680,440,.03,t,20.5,'PHOTO: NATE LOPER, CC BY 2.0',{name:'STAMFORD BRIDGE',py:-.3});
  const a=back(p(t,20,20.45));if(a>0)at(1400,790,-.04,a,()=>{g.save();shadow(30,14);g.fillStyle='#E0A93A';g.beginPath();g.roundRect(-330,-120,660,240,14);g.fill();g.restore();g.strokeStyle=K;g.lineWidth=5;g.strokeRect(-308,-98,616,196);T('ONE THING',-60,-5,62,ARC,K,'center');T('AT THE BRIDGE',-60,58,40,ARC,K,'center');T('?',215,72,190,BEV,R,'center')});
  stamp('NOT ON THE LIST',1420,955,88,-.06,R,t,22.2)}
function rich(t){const gr=p(t,23.95,24.25);[[I.abram,610,'ROMAN ABRAMOVICH','JOHN DOBSON, CC BY-SA 2.0',-.04,22.85],[I.boehly,1050,'TODD BOEHLY','DAVIDPMAYNARD, CC BY-SA 4.0',.015,23.1],[I.walter,1490,'MARK WALTER',"PM'S OFFICE OF JAPAN, CC BY 4.0",.045,23.35]].forEach(q=>print(q[0],q[1],560,400,500,q[4],t,q[5],q[3],{name:q[2],gray:gr}));
  rise('NO BILLIONAIRE OWNS IT',1050,190,104,BEV,R,t,22.85,'center')}
function fans(t){const z=1.05+.05*p(t,24.4,26.5);cover(CLIP.fans,0,0,W,H,z*1.45,.1,-1);const v=g.createLinearGradient(0,0,0,700);v.addColorStop(0,'rgba(60,4,12,.72)');v.addColorStop(1,'rgba(60,4,12,.05)');g.fillStyle=v;g.fillRect(0,0,W,H);g.save();shadow(26,8,.7);rise('THE FANS DO.',960,430,200,BEV,'#fff',t,24.62,'center');g.restore()}
function open(t){red();const a=p(t,26.1,26.6),dy=(1-out(a))*-900,sh=t>27.18?Math.exp(-(t-27.18)*9)*10*Math.sin(t*90):0,z=io(p(t,28.15,28.95));
  g.save();g.translate(960,540);g.scale(1+z*1.25,1+z*1.25);g.translate(-960-z*460,-540+z*60);g.translate(sh,sh*.6);ticket(960,500+dy,-.045-(1-out(a))*.35,1.12+.03*p(t,26.6,28.2),0,['CHELSEA','£1.6 BILLION','THE DEBT']);g.globalAlpha=1-z;stamp('WHO OWES IT?',1180,825,104,-.08,R,t,27.06);g.restore()}
function chapter(t){paper();g.fillStyle=R;g.fillRect(0,0,W,26);g.fillRect(0,H-26,W,26);
  const n=26;for(let i=0;i<n;i++)seat(110+i*68,930,46,i==0&&t>30.7?R:'#DCC79C');T('ROW A',110,1000,26,ARC,K,'center');T('ROW Z',1810,1000,26,ARC,K,'center');
  stamp('CHAPTER 1',960,300,72,-.03,R,t,30.15);rise('A SALE',960,560,170,BEV,K,t,30.4,'center');rise('NOBODY PLANNED',960,745,145,BEV,R,t,30.7,'center')}
// transitions: [start, seconds, kind]
const wipe=(t,a,d,f,dir)=>{const e=io(p(t,a,a+d));if(e<=0)return;g.save();g.translate(dir=='x'?(1-e)*W:0,dir=='y'?(1-e)*H:dir=='-y'?-(1-e)*H:0);f();g.restore()};
draw=t=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';
  if(t<3.75)money(t);
  if(t>=3.35&&t<11.9)wipe(t,3.35,.35,()=>{paper();list(t,3.5,[4.7,5.05,5.35,5.6],6.12);sign(t)},'y');
  if(t>=11.3&&t<14.9)wipe(t,11.3,.4,()=>{paper();tower(t)},'-y');
  if(t>=14.3&&t<19.7)wipe(t,14.3,.4,()=>cost(t),'y');
  if(t>=19.05&&t<23)wipe(t,19.05,.4,()=>{paper();missing(t)},'x');
  if(t>=22.6&&t<24.8)wipe(t,22.6,.32,()=>{paper();rich(t)},'x');
  if(t>=24.38&&t<26.5){if(t<24.5){g.fillStyle=R;g.fillRect(0,0,W*p(t,24.38,24.5),H)}else fans(t)}
  if(t<26.2)meter(t);
  if(t>=25.95&&t<30.2)wipe(t,25.95,.3,()=>open(t),'-y');
  if(t>=29.75)wipe(t,29.75,.45,()=>chapter(t),'y');
  const f=p(t,32,32.4);if(f>0){g.fillStyle=`rgba(20,0,4,${f})`;g.fillRect(0,0,W,H)}};
