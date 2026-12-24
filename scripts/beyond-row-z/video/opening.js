// Chelsea video, cold open and chapter 1 card (0 to 32 s). Rule: one main thing on screen at a time.
// Uses the brand drawing kit in brand/beyond-row-z/video-style/scene.js. Times are word times of the owner's voice.
const I={};let CLIP={};
const RATE=136404000/525600/60; // last year's interest, pounds per second
const needOpening=t=>{const n=[];if(t<3.8)n.push(['money',1+Math.min(119,Math.floor(t*30))]);if(t>24.2&&t<26.7)n.push(['fans',1+Math.min(FANS-1,Math.floor((t-24.2)*30))]);return n};
const cover=(im,x,y,w,h,z=1,px=0,py=0)=>{const s=Math.max(w/im.width,h/im.height)*z,iw=im.width*s,ih=im.height*s;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.drawImage(im,x+(w-iw)/2+px*(iw-w)/2,y+(h-ih)/2+py*(ih-h)/2,iw,ih);g.restore()};
const shadow=(b,o,a=.42)=>{g.shadowColor=`rgba(50,15,0,${a})`;g.shadowBlur=b;g.shadowOffsetY=o};
// headline that never runs off the screen
const fit=(s,f,z,w)=>{g.font=`${z}px ${f}`;const m=g.measureText(s).width;return m>w?z*w/m:z};
const hd=(s,y,z,c,t,t0,o={})=>rise(s,o.x||960,y,fit(s,o.f||BEV,z,o.w||1700),o.f||BEV,c,t,t0,o.al||'center');
const paper=()=>g.drawImage(paperCv,0,0);
function money(t){cover(CLIP.money,0,0,W,H,1.04+.05*t/3.5);g.fillStyle='rgba(60,4,12,.45)';g.fillRect(0,0,W,H);
  g.save();shadow(30,8,.7);rise('£1.6 BILLION',960,620,232,BEV,'#fff',t,1.05,'center');g.restore()}
const LIST=['SHARES IN THE CLUB HOLDINGS','BANK ACCOUNTS','OTHER COMPANY ASSETS'],LT=[4.65,5.1,5.5];
function list(t){paper();const f=p(t,6.05,6.4);T('THE LIST',260,280,64,ARC,R,'left',6);
  LIST.forEach((s,i)=>{const q=out(p(t,LT[i],LT[i]+.3));if(q<=0)return;const y=470+i*170;g.save();g.globalAlpha=q*(i?1-.82*f:1);if(!i){g.fillStyle='rgba(255,208,60,.9)';g.fillRect(238,y-84,1385*io(p(t,6.1,6.75)),114)}T(s,260+(1-q)*60,y,82,ARC,K);g.restore()});
  g.globalAlpha=.75*p(t,4.2,4.6);T('22 HOLDCO LTD ACCOUNTS 2025, PAGE 44',260,1010,24,ARC,'#6E5247','left',1);g.globalAlpha=1}
function sign(t){cover(I.sign,0,0,W,H,1+.06*p(t,6.9,11.7),1,0);stamp("DIDN'T BORROW IT",960,300,128,-.05,R,t,10.4)}
function tower(t){paper();const up=io(p(t,11.75,12.55)),dy=-640+up*640;g.save();g.translate(0,dy);
  g.strokeStyle=K;g.lineWidth=10;g.beginPath();g.moveTo(960,800);g.lineTo(960,1010);g.stroke();at(960,1230,0,1.25,()=>ground(0,0));
  folder(660,560,-.05,1.7,'22 HOLDCO');folder(1260,560,.04,1.7,'BLUECO 22');
  for(let i=0;i<8;i++){const u=(t-12.2)*1.1-i*.2;if(u>0&&u<1){const L=i%2;note((L?1260:660),-60+u*430,Math.sin(u*5+i)*.4,1.35,cl(Math.min(u,1-u)*10))}}g.restore()}
let darkCv;function dark(){if(!darkCv){darkCv=document.createElement('canvas');darkCv.width=W;darkCv.height=H;const q=darkCv.getContext('2d');q.fillStyle='#1d0d0c';q.fillRect(0,0,W,H);const v=q.createRadialGradient(960,460,60,960,460,1050);v.addColorStop(0,'rgba(150,70,40,.75)');v.addColorStop(1,'rgba(20,5,5,0)');q.fillStyle=v;q.fillRect(0,0,W,H)}g.drawImage(darkCv,0,0)}
const coin=(x,y)=>{g.fillStyle='#8A6420';g.beginPath();g.ellipse(x,y+9,46,15,0,0,7);g.fill();g.fillRect(x-46,y,92,9);g.fillStyle='#E0B24A';g.beginPath();g.ellipse(x,y,46,15,0,0,7);g.fill();g.strokeStyle='#F6DC93';g.lineWidth=2.5;g.beginPath();g.ellipse(x,y,35,10.5,0,0,7);g.stroke()};
// the counter is honest: it shows the interest since 0:00 at last year's rate. One coin on screen is one pound.
function cost(t){dark();const v='£'+(t*RATE).toFixed(2),D=170,z=1+.05*p(t,14.4,19);at(960,560,0,z,()=>{const tot=[...v].reduce((q,c)=>q+(c=='.'?80:D),0);let cx=-tot/2;for(const c of v){const q=c=='.'?80:D;T(c,cx+q/2,0,300,ARC,'#fff','center');cx+=q}});
  T('INTEREST SINCE YOU PRESSED PLAY',960,225,46,ARC,C,'center',3);T("AT LAST YEAR'S RATE",960,690,34,ARC,'#D9B98C','center',3);
  const n=Math.floor(t*RATE*io(p(t,14.7,17.4)));for(let i=0;i<n;i++)coin(148+(i%15)*116,985-Math.floor(i/15)*24)}
function missing(t){cover(I.seats,0,0,W,H,1.02+.07*p(t,19.2,22.9));g.fillStyle='rgba(20,5,10,.18)';g.fillRect(0,0,W,H);stamp('NOT ON THE LIST',960,540,150,-.06,R,t,22.0)}
function card(im,x,rot,t,t0,name,gr){const a=out(p(t,t0,t0+.3));if(a<=0)return;g.save();g.globalAlpha=cl(a*2);at(x,520+(1-a)*-140,rot+(1-a)*.12,1+(1-a)*.4,()=>{g.save();shadow(34,16);g.fillStyle='#fff';g.fillRect(-256,-336,512,740);g.restore();if(gr)g.filter=`grayscale(${gr}) brightness(${1-gr*.15})`;cover(im,-236,-316,472,610,1.02+.03*p(t,t0,t0+3));g.filter='none';T(name,0,360,40,ARC,K,'center')});g.restore()}
function rich(t){paper();const gr=p(t,23.95,24.2);card(I.abram,390,-.035,t,22.85,'ROMAN ABRAMOVICH',gr);card(I.boehly,960,.012,t,23.15,'TODD BOEHLY',gr);card(I.walter,1530,.04,t,23.45,'MARK WALTER',gr)}
function fans(t){cover(CLIP.fans,0,0,W,H,(1.05+.05*p(t,24.4,26.5))*1.45,.1,-1);const v=g.createLinearGradient(0,0,0,700);v.addColorStop(0,'rgba(60,4,12,.72)');v.addColorStop(1,'rgba(60,4,12,.05)');g.fillStyle=v;g.fillRect(0,0,W,H);g.save();shadow(26,8,.7);rise('THE FANS DO.',960,430,200,BEV,'#fff',t,24.62,'center');g.restore()}
function open(t){g.drawImage(redCv,0,0);const a=p(t,26.15,26.65),dy=(1-out(a))*-900,z=io(p(t,28.1,28.85));
  g.save();g.translate(960,540);g.scale(1+z*1.3,1+z*1.3);g.translate(-960-z*465,-540+z*10);ticket(960,540+dy,-.045-(1-out(a))*.35,1.16+.03*p(t,26.65,28.2),0,['CHELSEA','£1.6 BILLION','THE DEBT']);g.restore()}
function chapter(t,a,n,l1,l2){paper();g.globalAlpha=p(t,a+.25,a+.5);T(n,960,360,50,ARC,R,'center',10);g.globalAlpha=1;hd(l1,560,165,K,t,a+.5);hd(l2,740,145,R,t,a+.7)}
const wipe=(t,a,d,f,dir)=>{const e=io(p(t,a,a+d));if(e<=0)return;g.save();g.translate(dir=='x'?(1-e)*W:0,dir=='y'?(1-e)*H:dir=='-y'?-(1-e)*H:0);f();g.restore()};
const drawOpening=t=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';
  if(t<3.8)money(t);
  if(t>=3.4&&t<7.1)wipe(t,3.4,.35,()=>list(t),'y');
  if(t>=6.9&&t<11.8)sign(t);
  if(t>=11.3&&t<14.8)wipe(t,11.3,.4,()=>tower(t),'-y');
  if(t>=14.3&&t<19.6)wipe(t,14.3,.4,()=>cost(t),'y');
  if(t>=19.2&&t<23)wipe(t,19.2,.35,()=>missing(t),'y');
  if(t>=22.62&&t<24.5)wipe(t,22.62,.3,()=>rich(t),'x');
  if(t>=24.5&&t<26.5)fans(t);
  if(t>=25.95&&t<30.2)wipe(t,25.95,.3,()=>open(t),'-y');
  if(t>=29.75)wipe(t,29.75,.4,()=>chapter(t,29.75,'CHAPTER 1','A SALE','NOBODY PLANNED'),'y');};
