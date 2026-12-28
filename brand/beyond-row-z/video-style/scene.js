// Beyond Row Z - style sample. Everything is drawn in code; draw(t) is deterministic.
const W=1920,H=1080,R='#A3212F',RD='#8A1824',RD2='#7A1420',C='#F4E4C1',CL='#FBF1D9',K='#2A1A17',G='#2F7D4F';
const BEV='Bevan',ARC='ArchivoB';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const p=(t,a,b)=>cl((t-a)/(b-a));
const out=x=>1-Math.pow(1-x,3), io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const back=x=>{const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
let g;
const at=(x,y,r,s,f)=>{g.save();g.translate(x,y);g.rotate(r||0);g.scale(s,s);f();g.restore()};
const T=(s,x,y,sz,f,c,al='left',sp=0)=>{g.font=`${sz}px ${f}`;g.fillStyle=c;g.textAlign=al;g.letterSpacing=sp+'px';g.fillText(s,x,y);g.letterSpacing='0px'};
// headline: letters rise one after the other from behind a hidden line
function rise(s,x,y,sz,f,c,t,t0,al='left',t1=1e9){
  g.font=`${sz}px ${f}`;const w=g.measureText(s).width;let cx=al=='center'?x-w/2:al=='right'?x-w:x;
  g.save();g.beginPath();g.rect(0,y-sz*1.15,W*3,sz*1.42);g.clip();
  g.globalAlpha=1-p(t,t1,t1+.25);
  [...s].forEach((ch,i)=>{const a=p(t,t0+i*.028,t0+i*.028+.38);g.fillStyle=c;g.textAlign='left';if(a>0)g.fillText(ch,cx+g.measureText(s.slice(0,i)).width,y+(1-back(a))*sz*1.2)});
  g.restore()}
// label: colour block wipes in, then the text is revealed
function label(s,x,y,sz,bg,fg,t,t0){const a=out(p(t,t0,t0+.22)),b=out(p(t,t0+.16,t0+.42));if(a<=0)return;g.font=`${sz}px ${ARC}`;const w=g.measureText(s).width+sz*.8,h=sz*1.42;
  g.fillStyle=bg;g.fillRect(x,y,w*a,h);g.save();g.beginPath();g.rect(x,y,w*b,h);g.clip();T(s,x+sz*.4,y+sz*1.07,sz,ARC,fg);g.restore()}
// ink stamp: lands big, settles, inked edge
function stamp(s,x,y,sz,rot,c,t,t0,s2){const a=p(t,t0,t0+.16);if(a<=0)return;const sc=2.1-1.1*out(a);g.save();g.globalAlpha=cl(a*1.6)*.94;at(x,y,rot,sc,()=>{g.font=`${sz}px ${ARC}`;const w=g.measureText(s).width+sz*.9,h=sz*(s2?2.1:1.5);
  g.fillStyle='rgba(250,238,210,.97)';g.fillRect(-w/2,-h/2,w,h);g.strokeStyle=c;g.lineWidth=sz*.1;g.strokeRect(-w/2,-h/2,w,h);g.lineWidth=sz*.03;g.strokeRect(-w/2+sz*.13,-h/2+sz*.13,w-sz*.26,h-sz*.26);T(s,0,s2?sz*.08:sz*.36,sz,ARC,c,'center');if(s2)T(s2,0,sz*.72,sz*.4,ARC,c,'center')});g.restore()}
let paperCv,redCv,photo=null;
function mkBg(){const mk=(base,dark,gr)=>{const c=document.createElement('canvas');c.width=W;c.height=H;const q=c.getContext('2d');q.fillStyle=base;q.fillRect(0,0,W,H);let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
  for(let i=0;i<9000;i++){q.fillStyle=rnd()>.5?`rgba(255,255,255,${gr})`:`rgba(60,20,10,${gr})`;q.fillRect(rnd()*W,rnd()*H,1+rnd()*2.4,1+rnd()*2.4)}
  for(let i=0;i<14;i++){const x=rnd()*W,y=rnd()*H,r=200+rnd()*400,l=q.createRadialGradient(x,y,0,x,y,r);l.addColorStop(0,`rgba(120,60,20,${gr*.7})`);l.addColorStop(1,'rgba(120,60,20,0)');q.fillStyle=l;q.fillRect(0,0,W,H)}
  const v=q.createRadialGradient(W/2,H/2,500,W/2,H/2,1150);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,dark);q.fillStyle=v;q.fillRect(0,0,W,H);return c};
  paperCv=mk(CL,'rgba(110,70,30,.22)',.05);redCv=mk(R,'rgba(40,0,5,.55)',.045)}
const seat=(x,y,s,c)=>{g.fillStyle=c;g.beginPath();g.roundRect(x-s/2,y-s/2,s,s,[s*.38,s*.38,s*.1,s*.1]);g.fill()};
// the ticket: body + stub, d = tear distance
const TW=1240,TH=520,SX=300;
function part(body,z){const w=TW/2,h=TH/2,n=34,sx=w-SX;g.beginPath();
  if(body){g.moveTo(-w,-h);g.lineTo(sx,-h);for(let i=0;i<=16;i++)g.lineTo(sx+(i%2?9:-4)*z,-h+i*TH/16);g.lineTo(sx,h);g.lineTo(-w,h);g.lineTo(-w,n);g.arc(-w,0,n,Math.PI/2,-Math.PI/2,true);g.closePath()}
  else{g.moveTo(w,-h);g.lineTo(sx,-h);for(let i=0;i<=16;i++)g.lineTo(sx+(i%2?9:-4)*z,-h+i*TH/16);g.lineTo(sx,h);g.lineTo(w,h);g.lineTo(w,n);g.arc(w,0,n,Math.PI/2,Math.PI*1.5,false);g.closePath()}}
function ticket(x,y,rot,sc,d,lines){for(const b of[1,0])at(x,y,rot,sc,()=>{g.translate(b?-d*.35:d,b?0:d*.25);g.rotate(b?-d*.0002:d*.0009);
  g.save();g.shadowColor='rgba(30,0,0,.5)';g.shadowBlur=(b||d>0?46:0)*sc;g.shadowOffsetY=(b||d>0?26:0)*sc;part(b,cl(d/8));g.fillStyle=C;g.fill();g.restore();
  const w=TW/2,sx=w-SX;g.save();part(b,cl(d/8));g.clip();
  if(b){const cx=(-w+sx)/2+12;g.strokeStyle=R;g.lineWidth=6;g.strokeRect(-w+52,-TH/2+30,TW-SX-86,TH-60);g.lineWidth=2;g.strokeRect(-w+64,-TH/2+42,TW-SX-110,TH-84);
    T('BEYOND ROW Z',cx,-158,34,ARC,R,'center',9);T(lines[0],cx,-42,112,BEV,K,'center',2);g.fillStyle=R;g.fillRect(cx-320,-8,640,5);T(lines[1],cx,112,118,ARC,R,'center');T(lines[2],cx,184,34,ARC,K,'center',5)}
  else{g.strokeStyle=R;g.lineWidth=5;g.setLineDash([13,13]);g.beginPath();g.moveTo(sx+16,-TH/2);g.lineTo(sx+16,TH/2);g.stroke();g.setLineDash([]);const cx=sx+SX/2+4;T('ADMIT ONE',cx,-158,32,ARC,K,'center',3);T('Z',cx,58,240,BEV,R,'center');T('ROW',cx,112,34,ARC,K,'center',8);T(window.TNO||'No. 001',cx,184,32,ARC,K,'center',2)}
  g.restore()})}
function redSeats(t){[[930,110,RD],[1010,150,RD2]].forEach(([y,s,c],k)=>{for(let x=-90+k*50-(t*6)%0.001;x<W+s;x+=s*1.2)seat(x,y+s*.3,s,c)})}
// the stub that stays on screen: the channel's tracker
function tracker(t,t0,vals){const a=back(p(t,t0,t0+.5));if(a<=0)return;at(36,868+(1-a)*260,-.02,1,()=>{g.save();g.shadowColor='rgba(60,20,0,.35)';g.shadowBlur=18;g.shadowOffsetY=8;g.fillStyle=R;g.beginPath();g.moveTo(0,0);g.lineTo(300,0);g.lineTo(300,70);g.arc(300,86,16,-Math.PI/2,Math.PI/2,true);g.lineTo(300,172);g.lineTo(0,172);g.lineTo(0,102);g.arc(0,86,16,Math.PI/2,-Math.PI/2,true);g.closePath();g.fill();g.restore();
  T('WHO OWES IT?',150,46,26,ARC,C,'center',2);g.strokeStyle=C;g.setLineDash([7,7]);g.lineWidth=2;g.beginPath();g.moveTo(26,64);g.lineTo(274,64);g.stroke();g.setLineDash([]);
  let v=vals[0];for(const q of vals)if(t>=q[0])v=q;const b=back(p(t,v[0],v[0]+.35));g.save();g.beginPath();g.rect(20,72,260,94);g.clip();g.translate(0,(1-b)*90);v[1].forEach((s,i)=>T(s,150,v[1].length>1?110+i*38:142,v[2],ARC,'#fff','center'));g.restore()})}
// seat map: 26 rows A to Z, 1,600 seats
const S=[];(()=>{const cy=1625;for(let i=0;i<26;i++){const n=i==25?75:49+i,r=770+i*22+(i>12?14:0),pit=21.6/r;for(let j=0;j<n;j++){const a=(j-(n-1)/2)*pit;S.push([960+Math.sin(a)*r,cy-Math.cos(a)*r,i,a])}}})();
function seats(t){const T0=8.1,T1=12.6,e=p(t,T0,T1),n=Math.floor(1599*(e*e*(3-2*e))+(t>13.75?1:0));
  const z=io(p(t,12.7,13.7)),L=S[1599],sc=1+z*3.6,fx=960+(L[0]-960)*z,fy=540+(L[1]-540)*z;
  g.save();g.translate(960-z*40,540+z*60);g.scale(sc,sc);g.translate(-fx,-fy);
  S.forEach((s,i)=>{const appear=p(t,6.7+s[2]*.028,7.05+s[2]*.028);if(appear<=0)return;const on=i<n,fresh=on&&i>n-60&&t<T1;at(s[0],s[1]+(1-out(appear))*40,s[3],appear,()=>{let k=16;if(i==1599&&t>13.75){k=16*(1+.55*(1-out(p(t,13.75,14.2))))}seat(0,0,k*(fresh?1.15:1),on?(i==1599?'#D9962B':fresh?'#D8404F':R):'#DCC79C')})});
  if(z<.5){g.globalAlpha=(1-z*2)*p(t,7.5,7.8);T('ROW A',S[0][0]-22,S[0][1]+4,24,ARC,K,'right');const q=S[1525];T('ROW Z',q[0]-22,q[1]+8,24,ARC,K,'right')}
  g.restore();g.globalAlpha=1;
  if(z<1){g.globalAlpha=1-z;rise('ONE SEAT =',930,148,92,ARC,K,t,6.9,'right');rise('£1 MILLION',965,148,92,BEV,R,t,7.35);
    const a=p(t,8,8.3);g.globalAlpha=a*(1-z);T('£'+n.toLocaleString('en-GB')+' MILLION',960,1010,74,ARC,K,'center');g.globalAlpha=1}
  if(t>13.6){rise('THE LAST ONE IS IN',1050,560,66,ARC,K,t,13.9);rise('ROW Z',1050,710,150,BEV,R,t,14.15)}}
// money trail
const note=(x,y,r,s=1,a=1)=>{g.save();g.globalAlpha*=a;at(x,y,r,s,()=>{g.shadowColor='rgba(60,30,0,.25)';g.shadowBlur=8;g.shadowOffsetY=4;g.fillStyle='#5C9A6E';g.fillRect(-44,-24,88,48);g.shadowColor='transparent';g.strokeStyle='#E3F0DC';g.lineWidth=2.5;g.strokeRect(-38,-18,76,36);g.beginPath();g.arc(0,0,13,0,7);g.stroke();T('£',0,8,22,ARC,'#E3F0DC','center')});g.restore()};
const P0=[640,600],P1=[1010,350],P2=[1240,820],P3=[1580,590];
const bz=(u)=>{const v=1-u,f=i=>v*v*v*P0[i]+3*v*v*u*P1[i]+3*v*u*u*P2[i]+u*u*u*P3[i];return[f(0),f(1)]};
function bank(x,y){at(x,y,0,1,()=>{g.fillStyle=K;g.beginPath();g.moveTo(-190,-110);g.lineTo(0,-215);g.lineTo(190,-110);g.closePath();g.fill();g.fillRect(-175,-98,350,24);for(let i=0;i<5;i++)g.fillRect(-160+i*70,-68,40,160);g.fillRect(-190,98,380,30);g.fillStyle=C;g.beginPath();g.arc(0,-146,22,0,7);g.fill()})}
function folder(x,y,r,s,name){at(x,y,r,s,()=>{g.save();g.shadowColor='rgba(60,20,0,.35)';g.shadowBlur=22;g.shadowOffsetY=12;g.fillStyle='#C9963E';g.beginPath();g.roundRect(-170,-140,140,60,12);g.fill();g.beginPath();g.roundRect(-170,-110,340,230,10);g.fill();g.restore();g.fillStyle='#DDAE58';g.beginPath();g.roundRect(-170,-84,340,204,10);g.fill();T(name,0,36,44,ARC,K,'center')})}
function ground(x,y){at(x,y,0,1,()=>{const el=(rx,ry,c,dy=0)=>{g.fillStyle=c;g.beginPath();g.ellipse(0,dy,rx,ry,0,0,7);g.fill()};g.save();g.shadowColor='rgba(60,20,0,.35)';g.shadowBlur=26;g.shadowOffsetY=16;el(285,165,'#6E5247',34);g.restore();el(285,165,K,0);el(268,152,'#DCC79C');
  for(let r=0;r<5;r++)for(let i=0;i<54+r*7;i++){const a=i/(54+r*7)*Math.PI*2;seat(Math.cos(a)*(178+r*19),Math.sin(a)*(92+r*13.5),9,r%2?RD:R)}el(166,84,'#CDB487');g.fillStyle=G;g.beginPath();g.moveTo(-104,-46);g.lineTo(104,-46);g.lineTo(128,46);g.lineTo(-128,46);g.closePath();g.fill();g.strokeStyle='#E9F3E4';g.lineWidth=3;g.stroke();g.beginPath();g.moveTo(0,-46);g.lineTo(0,46);g.stroke();g.beginPath();g.ellipse(0,0,24,14,0,0,7);g.stroke()})}
function trail(t){const cx=io(p(t,18.1,19.3))*860+io(p(t,20.6,21.7))*670;g.save();g.translate(140-cx,0);
  const a=i=>back(p(t,i,i+.45));
  at(400,600,0,a(16.2),()=>bank(0,0));label('THE LENDERS',275,775,42,K,C,t,16.8);
  const dr=p(t,17.3,19.2);g.strokeStyle=R;g.lineWidth=6;g.setLineDash([16,14]);g.beginPath();for(let i=0;i<=80*dr;i++){const q=bz(i/80);i?g.lineTo(...q):g.moveTo(...q)}g.stroke();g.setLineDash([]);
  for(let i=0;i<9;i++){const u=((t-17.4)*.3-i*.112);const m=((u%1.008)+1.008)%1.008;if(u>0&&m<1){const q=bz(m);note(q[0],q[1]-6,Math.sin(m*9+i)*.22,1,cl(Math.min(m,1-m)*12))}}
  folder(1765,570,-.05,a(18.6),'22 HOLDCO');folder(2125,600,.04,a(18.85),'BLUECO 22');label('COMPANIES ABOVE THE CLUB',1712,790,42,K,C,t,19.2);stamp('THE LOAN IS HERE',1945,425,66,-.09,R,t,19.9);
  const d2=out(p(t,20.6,21.5));g.strokeStyle=K;g.lineWidth=8;g.beginPath();g.moveTo(2315,620);g.lineTo(2315+270*d2,620);g.stroke();if(d2>.5){g.globalAlpha=(d2-.5)*2;g.fillStyle=CL;g.fillRect(2375,590,150,60);T('OWN',2450,638,48,ARC,K,'center');g.globalAlpha=1}
  at(2890,600,0,a(20.9),()=>ground(0,0));label('THE FOOTBALL CLUB',2660,815,42,R,C,t,21.6);stamp('NOT HERE',2890,460,74,.08,G,t,22.5);
  g.restore();rise('FOLLOW',800,160,100,ARC,K,t,16.1,'right');rise('THE MONEY',835,160,100,BEV,R,t,16.35);
  g.globalAlpha=p(t,17,17.4);T('SOURCE: BLOOMBERG, 23 DEC 2026. A NEW LOAN IS REPORTED, NOT FINAL.',1880,1040,24,ARC,'#6E5247','right',1);g.globalAlpha=1}
function pic(t){const a=out(p(t,24.2,24.9)),zoom=1.04+.05*p(t,24,29);at(1260+(1-a)*900,555,.035+(1-a)*.2,1,()=>{const w=1010,h=640;g.save();g.shadowColor='rgba(60,20,0,.45)';g.shadowBlur=40;g.shadowOffsetY=20;g.fillStyle='#fff';g.fillRect(-w/2-22,-h/2-22,w+44,h+100);g.restore();g.save();g.beginPath();g.rect(-w/2,-h/2,w,h);g.clip();const s=Math.max(w/photo.width,h/photo.height)*zoom;g.filter='sepia(.18) contrast(1.05)';g.drawImage(photo,-photo.width*s/2,-photo.height*s/2,photo.width*s,photo.height*s);g.restore();T(PHOTO.cap,-w/2,h/2+48,27,ARC,K);T(PHOTO.credit,w/2,h/2+48,18,ARC,'#6E5247','right');
   for(const[x,y,r]of[[-w/2,-h/2-10,-.6],[w/2,-h/2-10,.6]])at(x,y,r,1,()=>{g.fillStyle='rgba(226,200,140,.82)';g.fillRect(-85,-24,170,48)})});
  label('STAMFORD BRIDGE',90,330,62,R,C,t,25);label('HOME SINCE 1905',90,436,62,K,C,t,25.5);label('SEAT 1,600: ROW Z',90,542,62,'#C9963E',K,t,26)}
const END=photo=>photo?28.6:24.2;
function draw(t){const E=END(photo),Q=E+6;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
  if(t<6.6){g.drawImage(redCv,0,0);redSeats(t);const a=p(t,.25,.85),dy=(1-out(a))*-900,sh=t>3.02?Math.exp(-(t-3.02)*9)*10*Math.sin(t*90):0;g.save();g.translate(sh,sh*.6);ticket(960,500+dy,-.045-(1-out(a))*.35,1.12+.05*p(t,.8,6.5),0,['CHELSEA','£1.6 BILLION','THE DEBT']);stamp('WHO OWES IT?',1240,815,104,-.08,R,t,2.9);g.restore()}
  if(t>=6.1&&t<E+.6){const y=(1-io(p(t,6.1,6.7)))*H;g.save();g.translate(0,y);g.drawImage(paperCv,0,0);
    const x1=io(p(t,15.3,16)),x2=photo?io(p(t,23.7,24.4)):0;
    if(t<16){g.save();g.translate(-x1*W,0);seats(t);g.restore()}
    if(t>15.3&&t<24.5){g.save();g.translate((1-x1)*W-x2*W,0);trail(t);g.restore()}
    if(photo&&t>23.7){g.save();g.translate((1-x2)*W,0);pic(t);g.restore()}
    tracker(t,7.6,[[7.6,['?'],78],[20,['THE PARENT','COMPANIES'],33]]);g.restore()}
  if(t>=E){const y=(1-io(p(t,E,E+.6)))*H;g.save();g.translate(0,y);g.drawImage(redCv,0,0);redSeats(t);
    const tr=p(t,E+2.1,E+2.9);ticket(930-20*out(tr),345,-.03,.86,out(tr)*150,['CHELSEA','£1.6 BILLION','THE DEBT']);
    rise('KEEP YOUR TICKET.',960,745,84,ARC,C,t,E+2.5,'center');rise("I'LL SEE YOU BEYOND ROW Z.",960,870,84,BEV,'#fff',t,E+3.3,'center');g.restore()}
  const f=p(t,Q+.1,Q+.6);if(f>0){g.fillStyle=`rgba(20,0,4,${f})`;g.fillRect(0,0,W,H)}}
