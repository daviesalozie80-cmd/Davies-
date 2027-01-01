// Video 3, 3 Rich Football Clubs Died the Same Way. Times are word times of the owner's voice.
// SC = scenes [start, draw(t, start), options]. Options: c clip name, r clip speed, o first frame, fz time when the clip freezes, k 1 = hard cut.
const SC=[];const add=(a,f,o={})=>SC.push([a,f,o]);const DUR=548;
const clipNo=(s,t)=>1+Math.max(0,Math.min(NUM[s[2].c]-1,Math.floor((s[2].o||0)+((s[2].fz?Math.min(t,s[2].fz):t)-s[0])*30*(s[2].r||1))));
const sceneAt=t=>{let i=0;while(i+1<SC.length&&SC[i+1][0]<=t)i++;return i};
const TR=.3;
const need=t=>{const i=sceneAt(t),n=[];for(const k of t-SC[i][0]<TR&&i&&!SC[i][2].k?[i-1,i]:[i])if(SC[k][2].c)n.push([SC[k][2].c,clipNo(SC[k],t)]);return n};
const M_='Photo: Vladimir Mayorov, CC BY-SA 3.0',TW_='Photo: Tim Wu, CC BY-SA 4.0',VG='Video: Nabi Gitinov (GNabi), CC BY',VM='Video: muhammadanji, CC BY';
const gPS=[135.0,136.8,151.6,174.6],aPS=[212.0,246.6,253.3,277.0],cPS=[305.5,328.9,342.2,355.8];
const GR=(t,x,y,s,r,ps,o)=>club(x,y,s,r,'GRETNA','SCOTLAND',t,ps,o),AN=(t,x,y,s,r,ps,o)=>club(x,y,s,r,'ANZHI','RUSSIA',t,ps,o),GU=(t,x,y,s,r,ps,o)=>club(x,y,s,r,'GUANGZHOU','CHINA',t,ps,o);
const drop=(t,a,d=.5)=>(1-back(p(t,a,a+d)))*-950;
// ================= 1 the clash
add(0,t=>{clip('esmile',1.06,.0);const v=g.createLinearGradient(0,560,0,1080);v.addColorStop(0,'rgba(20,4,6,0)');v.addColorStop(1,'rgba(20,4,6,.85)');g.fillStyle=v;g.fillRect(0,0,W,H);cr(VG,t,.1)},{c:'esmile',o:22,r:.8});
add(2.3,t=>{rays(t);cut(I.etoocut,960,1240,1060,t,2.3);bar(770,210,'30,8,8',.86*p(t,2.5,2.7));if(t<4.45)big('BEST PAID IN THE WORLD',918,118,t,2.55);else big("SAMUEL ETO'O",925,160,t,4.5);cr(M_,t,3)},{k:1});
add(5.75,t=>{paper();[['REAL MADRID',6.4,360],['MANCHESTER CITY',7.9,690]].forEach((r,i)=>{const q=out(p(t,r[1]-.2,r[1]+.1));if(q<=0)return;g.save();g.globalAlpha=q;T(r[0],960,r[2]+(1-q)*60,fit(r[0],BEV,170,1500),BEV,K,'center');g.restore();const c=io(p(t,r[1]+.35,r[1]+.65));g.font=`170px ${BEV}`;const w=Math.min(1500,g.measureText(r[0]).width)/2+40;if(c>0){g.strokeStyle='#E5122B';g.lineWidth=22;g.lineCap='round';g.beginPath();g.moveTo(960-w,r[2]-46);g.lineTo(960-w+2*w*c,r[2]-62);g.stroke()}})});
add(9.35,t=>{const X=map('w',t,[[9.3,28,46,32],[10.0,44,44.5,58,1.3]],{Russia:'#D98A7C',Italy:'#E6C79A'}),a=X(9.19,45.46),b=X(47.5,42.98);fly(a,b,t,9.45,1.1);pin(a,'MILAN',t,9.4,{z:44});pin(b,'ANZHI',t,10.3,{z:76,left:1})});
add(11.45,t=>{print_('fup',t,11.4);say('HEARD OF THEM?',1040,54,t,12.3);cr(VM,t,11.6)},{c:'fup',o:15,k:1});
// ================= 2 the danger
add(13.75,t=>{ph(I.arena,t,13.7,2.6,{z:1.1,dz:.12,py:.25,sh:.36});big('11 YEARS LATER',590,190,t,13.85);cr('Photo, 2014: Maqivi, CC BY-SA 3.0',t,14)});
add(15.7,t=>{red();AN(t,960,540+drop(t,15.65),1.08,-.03,[]);stamp('NO LONGER PROFESSIONAL',960,720,92,-.07,'#C2101F',t,16.85)});
add(17.95,t=>{red();big('NOT THE ONLY ONE',590,180,t,18.0)},{k:1});
add(19.75,t=>{const X=map('uk',t,[[19.7,-4.2,55.4,150],[20.4,-3.3,55.1,420,1]],{Scotland:'#D98A7C'});pin(X(-3.07,54.995),'GRETNA',t,20.3,{z:80})});
add(21.45,t=>{ph(I.final,t,21.4,2.4,{z:1.05,py:-.2,dz:.1});cr('Photo, 2006: Davy Allan, public domain',t,21.5);big('CUP FINAL',920,160,t,21.9)},{k:1});
add(23.0,t=>{red();GR(t,960,540+drop(t,22.95),1.08,.03,[]);stamp('GONE',960,700,190,-.08,'#C2101F',t,24.15)});
add(24.85,t=>{const X=map('w',t,[[24.8,95,38,17],[25.1,112,27,46,1]],{China:'#D98A7C'});pin(X(113.3,23.1),'GUANGZHOU',t,25.2,{z:74})});
add(26.35,t=>{ph(I.seoul,t,26.3,2.2,{z:1.08,dz:.1});cr('Photo: Alexchen4836, CC BY-SA 3.0',t,26.5);big('CHAMPIONS OF ASIA. TWICE.',940,110,t,26.8)},{k:1});
add(28.2,t=>{red();GU(t,960,540+drop(t,28.15),1.08,-.02,[]);stamp('OVER',960,700,190,.07,'#C2101F',t,29.2)});
// ================= 3 the question and the promise
add(29.95,t=>{red();AN(t,430,540+drop(t,29.95),.95,-.05,[]);GR(t,960,540+drop(t,30.25),.95,.01,[]);GU(t,1490,540+drop(t,30.55),.95,.05,[])});
add(32.4,t=>{dark();big('WHY DID THEY ALL DIE',480,150,t,32.45);big('THE SAME WAY?',690,210,t,33.5,{c:C})});
add(34.85,t=>{red();['1','2','3'].forEach((n,i)=>{const q=pop(t,34.95+i*.5);if(q>0)at(480+i*480,540,0,q,()=>{g.save();shadow(30,14);g.fillStyle=C;g.beginPath();g.arc(0,0,190,0,7);g.fill();g.restore();T(n,0,95,260,BEV,R,'center')})})});
add(36.85,t=>{const X=map('uk',t,[[36.8,-3,54.4,105],[37.4,-1.8,52.6,190,1.2]],{England:R});if(t>39.5)big('COULD IT HAPPEN HERE?',600,120,t,39.7)});
add(41.5,t=>{red();const a=p(t,41.5,42.0);ticket(960,540-(1-out(a))*900,-.045-(1-out(a))*.35,1.16,0,['3 CLUBS','DIED','THE SAME WAY'])});
// ================= 4 the person
// if a LICENSED photo of Mileson is saved as img/mileson.jpg it is used here with MCR as its credit; until then, the Gretna ground
const MCR='Photo: licensed';
add(43.05,t=>{ph(I.mileson||I.raysign,t,43,2.9,{z:1.05,dz:.08,sh:I.mileson?.05:.3});if(I.mileson)bar(770,260,'24,6,8',.8*p(t,44.3,44.6));const y=I.mileson?890:770;big('BROOKS MILESON',y,I.mileson?130:180,t,44.4);say('OWNER OF GRETNA',y+(I.mileson?90:110),I.mileson?60:72,t,44.75,{sp:4});cr(I.mileson?MCR:'Photo, 2006: Officially Mr X, CC BY-SA 4.0',t,43.3)});
add(45.75,t=>{const X=map('uk',t,[[45.7,-2.2,54.9,330],[46,-1.6,54.9,480,2]],{England:'#E6C79A'});pin(X(-1.38,54.906),'SUNDERLAND',t,46.4,{z:70,left:1});if(t>47.2)lit(()=>hd('1947',960,190,R,t,47.3,{x:1500}),16,6,.25)});
add(48.65,t=>{paper();big('1982',330,170,t,48.75,{c:K});at(960,620,-.03,1.1*pop(t,49.3),()=>{g.save();shadow(34,16);g.fillStyle='#fff';g.fillRect(-430,-170,860,340);g.restore();g.fillStyle='#D9CDB8';for(let i=0;i<4;i++)g.fillRect(-370,-110+i*58,i==3?360:740,20)});stamp('JOB LOST',960,620,150,-.08,'#C2101F',t,50.1)});
add(51.5,t=>{paper();const n=Math.floor(28*p(t,51.8,55.4));for(let i=0;i<n;i++){const r=Math.floor(i/7),q=out(p(t,51.8+i*.125,52.1+i*.125));g.fillStyle=(i*7+r)%3?R:RD;g.fillRect(230+(i%7)*212+(r%2?-60:0),830-r*104-(1-q)*260,200,92)}g.fillStyle=K;g.fillRect(150,924,1620,14);big('HIS OWN COMPANY',300,140,t,52.9,{c:K})});
add(55.35,t=>{clip('money',1.05,.4,'60,4,12');big('A RICH MAN',600,220,t,56.6)},{c:'money',r:1.1});
add(58.05,t=>{clip('town',1.04,.12);big('HE LOVED SMALL CLUBS',590,150,t,58.5)},{c:'town',o:0,r:1.1});
add(62.0,t=>{paper();grid(72,12,245,330,130,112,1.2,t,1e9,1,0,{in:62.2,step:.025});big('MORE THAN 70 CLUBS',190,130,t,62.9,{c:K});src('REPORTED IN TRIBUTES AND ON WIKIPEDIA',t,64)});
add(66.0,t=>{clip('fansa',1.05,.35,'60,4,12');big('FANS SAVING THEIR TEAMS',590,140,t,67.2)},{c:'fansa',o:0,r:1});
add(69.3,t=>{ph(I.raysign,t,69.3,5.4,{z:1.02,dz:.1,sh:t>73.9?.45:.1});if(t>73.9)big('GRETNA',620,330,t,74.0);else big('2002',940,180,t,70.3);cr('Photo, 2006: Officially Mr X, CC BY-SA 4.0',t,69.6)});
add(74.75,t=>{const X=map('uk',t,[[74.7,-3.6,55.2,230],[75.2,-3.05,55.03,900,1.6]],{Scotland:'#D98A7C',England:'#E6C79A'});pin(X(-3.067,54.996),'GRETNA',t,75.3,{z:74});if(t>76.6){T('SCOTLAND',...[520,260],70,ARC,'#7A3A30','center',10);T('ENGLAND',...[1330,900],70,ARC,'#7D6138','center',10)}});
add(78.55,t=>{ph(I.street,t,78.5,2.6,{z:1.12,dz:.03,px:-.9,px2:.8,sh:.18});big('3,000 PEOPLE',930,170,t,79.0);cr('Photo, 2015: John M, CC BY-SA 2.0',t,78.8)},{k:1});
add(80.95,t=>{const n=300*io(p(t,82.0,83.3));bowl(t,n,{corner:1,r:8});T('1 DOT = 10 PEOPLE',70,1040,26,ARC,DIM,'left',2);if(t>82.3)lit(()=>sm('THE WHOLE TOWN',100,64,R,t,82.4),8,3,.15)});
// ================= 5 how it began
add(86.3,t=>{ph(I.ray,t,86.3,4,{z:1.06,dz:.1,sh:.15});cr('Photo, 2009: Michael Graham, CC BY-SA 2.0',t,86.6);big("CAN'T PAY FOR STARS",590,160,t,87.7)});
add(89.9,t=>{paper();for(let i=0;i<5;i++){const q=pop(t,90.1+i*.16);if(q>0)at(470+i*245,560,(i-2)*.05,q,()=>{g.save();shadow(22,10);g.fillStyle=R;g.fillRect(-100,-190,200,380);g.restore();T('ADMIT',0,-60,44,ARC,C,'center');T('1',0,70,130,BEV,C,'center')})}big('NOT ENOUGH TICKETS',930,120,t,91.3,{c:K})});
add(92.4,t=>{clip('money',1.05,.35,'60,4,12');big('SO HE PAID.',600,230,t,92.6)},{c:'money',o:60,r:1,k:1});
const SH=[['BOTTOM DIVISION',860],['THE NEXT ONE',660],['ONE MORE UP',460],['THE TOP LEAGUE',260]];
function ladder(t,lv){paper();SH.forEach((r,i)=>{const on=lv>=i-.02;g.save();shadow(18,9,.3);g.fillStyle=on?R:'#DCC79C';g.fillRect(360+i*60,r[1],1200-i*120,110);g.restore();T(r[0],960,r[1]+76,58,ARC,on?'#fff':'#8d7551','center',2)});const k=Math.min(2.999,lv),i=Math.floor(k),f=k-i,y=mix(SH[i][1],SH[i+1][1],f)-Math.sin(f*Math.PI)*60,x=345+lv*60;g.save();shadow(18,8);g.fillStyle=K;g.fillRect(x-5,y-120,10,120);g.fillStyle=G;g.beginPath();g.moveTo(x+5,y-122);g.lineTo(x+205,y-122);g.lineTo(x+182,y-90);g.lineTo(x+205,y-58);g.lineTo(x+5,y-58);g.fill();g.restore();T('GRETNA',x+18,y-77,36,ARC,'#fff')}
add(93.75,t=>{ladder(t,io(p(t,95.4,96.1))+io(p(t,98.0,98.7)));if(t<99.3&&t>95.3)cup(1690,500,1.1*pop(t,95.5));if(t>98)cup(1690,760,1.1*pop(t,98.2))});
add(99.4,t=>{ladder(t,2+io(p(t,100.9,101.6)));cup(1690,500,1.1);cup(1690,760,1.1);if(t>101)cup(1690,240,1.1*pop(t,101.1))},{k:1});
add(102.1,t=>{red();for(let i=0;i<3;i++){const q=pop(t,102.15+i*.2);if(q>0)cup(480+i*480,480,2.1*q)}big('3 TITLES. 3 SEASONS.',880,140,t,102.7)});
add(104.1,t=>{ph(I.final,t,104.1,6.5,{z:1.02,dz:.16,py:-.1});cr('Photo, 2006: Davy Allan, public domain',t,104.3);if(t>107.7){bar(760,230,'24,6,8',.8*p(t,107.7,108));big('13 MAY 2006',925,170,t,107.9)}},{k:1});
add(110.5,t=>{const n=5123*io(p(t,110.9,114.2));bowl(t,n,{y:610});lit(()=>T(Math.round(51232*io(p(t,110.9,114.2))).toLocaleString('en-GB'),960,105,104,BEV,K,'center'),6,2,.1);T('HAMPDEN PARK. 1 DOT = 10 PEOPLE',70,1048,26,ARC,DIM,'left',2)});
add(115.25,t=>{dark();g.save();shadow(40,18,.6);g.fillStyle='#15100F';g.beginPath();g.roundRect(210,270,1500,520,26);g.fill();g.restore();g.strokeStyle=GOLD;g.lineWidth=6;g.strokeRect(236,296,1448,468);T('GRETNA',560,430,fit('GRETNA',ARC,110,560),ARC,'#fff','center');T('HEARTS',1360,430,110,ARC,'#fff','center');T('1',560,680,230,ARC,GOLD,'center');T('1',1360,680,230,ARC,GOLD,'center');T('-',960,650,160,ARC,'#fff','center');stamp('LOST ON PENALTIES',960,850,100,-.04,'#C2101F',t,118.9)});
add(120.55,t=>{ladder(t,3);if(t>122.6)big('WITH CELTIC AND RANGERS',108,70,t,122.8,{c:K})});
function pillar(t,ill,fall){paper();const sh=ill?Math.sin(t*26)*5*ill:0,f=fall*fall;for(const[i,s,w,c]of[[0,'PLAYERS',1000,R],[1,'TROPHIES',860,RD],[2,'THE WHOLE CLUB',720,K]])at(960+sh+f*(i-1)*260,520-i*128+f*(420+i*110),f*(i-1)*.45+sh*.0016,1,()=>{g.save();shadow(24,12,.4);g.fillStyle=c;g.fillRect(-w/2,-60,w,118);g.restore();T(s,0,22,64,ARC,'#fff','center',3)});g.save();g.globalAlpha=1-fall;g.save();shadow(20,8,.4);g.fillStyle=GOLD;g.fillRect(915+sh*.4,580,90,380);g.restore();at(960+sh*.4,770,-Math.PI/2,1,()=>T('ONE MAN',0,22,62,ARC,K,'center',4));g.restore();g.fillStyle=K;g.fillRect(360,960,1200,14)}
add(124.45,t=>{pillar(t,0,0)});
// ================= 6a Gretna falls
add(128.45,t=>{red();cal(960,560,1.15,-.03,'FEB','2008',t,128.5)});
add(131.8,t=>{clip('pitch',1.05,.5,'14,10,16');big('TOO ILL TO CARRY ON',590,150,t,134.8)},{c:'pitch',o:120,r:.6});
add(136.25,t=>{gray(p(t,136.9,137.1),()=>clip('money',1.05,.35,'40,10,14'));big('THE MONEY STOPPED',600,180,t,136.5)},{c:'money',o:20,r:1.2,fz:137.0,k:1});
add(138.0,t=>{pillar(t,1-p(t,138.3,138.6),io(p(t,138.3,139.4)))});
add(139.6,t=>{red();cal(960,560,1.15,-.02,'FEB','2008',t,-9,{sub:t>141.2?'WAGES LATE':''})});
add(143.1,t=>{red();cal(960,560,1.15,.015,'MARCH','2008',t,-9);rip(960,560,1.15,-.02,'FEB','2008',t,143.15)},{k:1});
add(144.3,t=>{ph(I.ray,t,144.3,5,{z:1.15,dz:.06,sh:.38});if(t<145.9)big('ADMINISTRATION',590,180,t,144.4);else{big("CAN'T PAY ITS BILLS",530,150,t,146.0);say('OUTSIDERS COME IN TO RUN IT',680,62,t,146.5)}cr('Photo, 2009: Michael Graham, CC BY-SA 2.0',t,144.5)});
add(149.2,t=>{paper();const f=p(t,150.5,151.2);jersey(960,600+f*f*1100,1.7,'#1E1A1A','',{band:1,tc:'#fff',r:f*.5});big('CAPTAIN: JOB LOST',140,110,t,150.3,{c:K})});
add(151.1,t=>{paper();for(let i=0;i<22;i++){const x=215+(i%11)*149,y=400+Math.floor(i/11)*300,f=p(t,152.6+((i*7)%22)*.12,153.3+((i*7)%22)*.12);if(f<1)jersey(x,y+f*f*900,.3,'#1E1A1A','',{r:f*(i%2?.8:-.8),a:1-f*.4})}big('22 MORE PLAYERS',180,130,t,151.5,{c:K});if(t>155.3)big('AND COACHES TOO',620,150,t,155.4,{c:R})});
add(156.5,t=>{clip('empty',1.04,.35,'20,10,14');big('THE CROWD WENT TOO',590,160,t,156.9)},{c:'empty',k:1});
add(158.1,t=>{red();cal(960,560,1.15,-.02,'APRIL','2008',t,-9,{sub:'TOP LEAGUE, AT HOME'});rip(960,560,1.15,.015,'MARCH','2008',t,158.2)});
add(160.9,t=>{const k=io(p(t,161.1,162.9)),n=mix(5123,43,k);bowl(t,n,{y:610,dark:1,col:'#F2C14E',r:n<60?9:7.4});lit(()=>T(Math.round(mix(51232,431,k)).toLocaleString('en-GB'),960,110,118,BEV,'#fff','center'));T('1 DOT = 10 PEOPLE',70,1048,26,ARC,'#D9B98C','left',2)});
add(164.3,t=>{paper();for(let i=0;i<8;i++){const q=out(p(t,164.5+i*.22,165.0+i*.22));if(q>0)bus(360+(i%4)*400+(1-q)*-900,420+Math.floor(i/4)*260,1.02)}big('ABOUT 8 BUSES',200,140,t,166.0,{c:K})});
add(167.7,t=>{red();T('2006',520,330,80,ARC,C,'center',6);T('2008',1400,330,80,ARC,C,'center',6);lit(()=>{T('51,232',520,600,230,BEV,'#fff','center');if(t>169)at(1400,600,0,pop(t,169.05),()=>T('431',0,0,230,BEV,GOLD,'center'))});g.fillStyle='rgba(255,255,255,.3)';g.fillRect(957,260,5,420)});
add(170.9,t=>{ph(I.ray,t,170.9,2,{z:1.3,dz:.06,px:.4,sh:.3});big('NO BUYER CAME',590,180,t,171.0);cr('Photo, 2009: Michael Graham, CC BY-SA 2.0',t,171)},{k:1});
add(172.1,t=>{red();GR(t,960,540,1.14,.015,[172.5,172.9,173.3,174.4]);stamp('CLOSED',960,-20+720,170,-.08,'#C2101F',t,175.1)});
add(175.9,t=>{dark();big('BROOKS MILESON',520,170,t,176.0);say('1947 TO 2008',660,80,t,176.6,{sp:8})});
add(180.25,t=>{clip('town',1.06,.2);big('NOT THE BAD GUY',590,180,t,181.6)},{c:'town',o:150,r:.7});
add(186.15,t=>{paper();[['PLAYERS',188.2,1],['FANS',188.8,1],['TROPHIES',189.7,1],['A PLAN FOR THE BAD DAY',191.6,0]].forEach((r,i)=>{const q=out(p(t,r[1],r[1]+.3));if(q<=0)return;g.save();g.globalAlpha=q;const y=270+i*205;tick(430,y-30,1.25,r[2]);T(r[0],560+(1-q)*60,y,fit(r[0],ARC,118,1180),ARC,r[2]?K:'#C2101F');g.restore()});if(t<188.1)big('IT TELLS YOU SOMETHING',590,130,t,186.3,{c:K})});
add(193.95,t=>{clip('pitch',1.04,.25);big(t<196.9?'ONLY SMALL CLUBS?':'JUST BAD LUCK?',590,170,t,t<196.9?195.0:197.3)},{c:'pitch',o:180,r:.9});
add(200.4,t=>{gray(1-p(t,201.9,202.3),()=>ph(I.kerw,t,200.4,2.8,{z:1.0,dz:.09,py:1}));if(t>202){bar(800,200,'30,8,8',.85);big('A BILLIONAIRE',940,150,t,202.05)}cr('Photo, 2010: Hlebushek, CC BY-SA 4.0',t,201)});
// ================= 6b Anzhi
add(203.05,t=>{const X=map('w',t,[[203,45,48,24],[203.5,48.5,43.2,120,1.5]],{Russia:'#D98A7C'});pin(X(47.5,42.98),'MAKHACHKALA',t,204.0,{z:70,left:1});if(t>205)T('CASPIAN SEA',...X(50.9,42.4),44,ARC,'#4F6F6B','center',4)});
add(207.75,t=>{ph(I.kerw,t,207.7,4,{z:1.0,dz:.07,py:1});const v=g.createLinearGradient(0,620,0,1080);v.addColorStop(0,'rgba(20,4,6,0)');v.addColorStop(1,'rgba(20,4,6,.9)');g.fillStyle=v;g.fillRect(0,0,W,H);big('SULEYMAN KERIMOV',930,150,t,210.0);cr('Photo, 2010: Hlebushek, CC BY-SA 4.0',t,208)},{k:1});
add(211.75,t=>{red();AN(t,960,540+drop(t,211.7,.35),1.1,-.02,[212.5])});
add(213.5,t=>{rays(t);cut(I.carloscut,960,1390,1290,t,213.7);bar(790,210,'30,8,8',.86*p(t,214.2,214.5));if(t<216)big('ROBERTO CARLOS',935,150,t,214.3);else big('WORLD CUP WINNER',935,140,t,216.05);cr(M_,t,214)});
add(218.1,t=>{clip('esign',1.05,.0);bar(820,190,'24,6,8',.8*p(t,218.3,218.6));big("THEN ETO'O",955,140,t,218.35);cr(VG,t,218.3)},{c:'esign',o:10,r:1,k:1});
add(220.6,t=>{rays(t);cut(I.etoocut,560,1180,1010,t,220.6);big('€20M',560,270,t,221.9,{x:1380,w:900});say('A YEAR, AFTER TAX',690,64,t,223.3,{x:1380,w:850});say('REPORTED',330,46,t,221.9,{x:1380,sp:6});cr(M_,t,221)},{k:1});
add(225.1,t=>{dark();big('€50,000+',500,290,t,225.5);if(t<227.9)say('EVERY SINGLE DAY',680,84,t,226.8,{sp:4});else['MON','TUE','WED','THU','FRI','SAT','SUN'].forEach((d,i)=>{const q=pop(t,227.95+i*.07);if(q>0)at(330+i*210,770,0,q,()=>{g.fillStyle=i>4?GOLD:C;g.beginPath();g.roundRect(-92,-92,184,184,18);g.fill();T(d,0,-20,46,ARC,K,'center');T(i>4?'OFF':'',0,0,1,ARC,K,'center');T('€',0,62,76,ARC,i>4?K:R,'center')})});if(t>228.6)say('EVEN ON HIS DAYS OFF',970,58,t,228.7)});
add(229.6,t=>{clip('moscow',1.03,.1);big('THE TEAM LIVED IN MOSCOW',930,120,t,230.6);cr('Video: Jamal El Serwy, CC BY',t,229.8)},{c:'moscow',k:1});
add(232.2,t=>{clip('plane',1.03,.05);big('IN FOR THE GAME',940,130,t,232.9)},{c:'plane',k:1});
add(234.0,t=>{clip('take',1.03,.0);big('OUT AGAIN',940,150,t,234.4)},{c:'take',o:20,k:1});
add(235.7,t=>{print_('fup',t,235.7,{r:.012,h:760,y:430});big(t<237.6?'3RD IN RUSSIA':'AND INTO EUROPE',1000,120,t,t<237.6?236.2:237.75);cr(VM,t,235.9)},{c:'fup',o:110});
add(238.95,t=>{red();cal(960,560,1.15,-.02,'AUGUST','2013',t,239.0)});
add(241.5,t=>{paper();sheet(960,560,1100,820,-.012,()=>{T('CLUB STATEMENT',-480,-310,44,ARC,DIM,'left',4);T('NEW LONG',0,-120,150,BEV,K,'center');T('TERM PLAN',0,50,150,BEV,K,'center');g.fillStyle='#D9CDB8';for(let i=0;i<3;i++)g.fillRect(-480,160+i*56,i==2?520:960,18)});stamp('= BUDGET CUT',960,790,140,-.05,'#C2101F',t,245.3);src('OUR WORDS, NOT THE REAL DOCUMENT',t,242)});
add(246.9,t=>{red();const c=['#F2C528','#F2C528','#F2C528','#F2C528','#F2C528'];for(let i=0;i<5;i++){const x=250+i*355,q=pop(t,247.0+i*.09);if(q>0){jersey(x,470,.7*q,c[i],'',{});}const z=pop(t,247.7+i*.16);if(z>0)stubPrice(x+6,540,.08*(i%2?1:-1),.52*z,'FOR SALE')}if(t>248.6)big('SIGNED WEEKS BEFORE',930,120,t,249.3)});
add(251.2,t=>{paper();const u=io(p(t,252.2,253.2)),v=io(p(t,252.9,253.9));jersey(mix(420,1180,u),480,1,u>.5?'#1F4FB4':'#F2C528',"ETO'O",{tc:u>.5?'#fff':K});jersey(mix(420,1620,v),800,1,v>.5?'#1F4FB4':'#F2C528','WILLIAN',{tc:v>.5?'#fff':K});big('ANZHI',190,110,t,251.3,{x:420,w:600,c:K});big('CHELSEA',190,110,t,253.9,{x:1370,w:700,c:'#1F4FB4'})});
add(255.7,t=>{paper();big("UEFA'S SPENDING RULES?",590,140,t,255.9,{c:K})});
add(258.0,t=>{ph(I.kerw,t,258,3.6,{z:1.1,dz:.22,py:.9,sh:.05});bar(800,190,'20,5,7',.82*p(t,258.9,259.2));big('HE NEVER EXPLAINED',935,140,t,259.0);cr('Photo, 2010: Hlebushek, CC BY-SA 4.0',t,258.3)});
add(261.3,t=>{ph(I.arena,t,261.3,6,{z:1.12,dz:.1,py:.1,sh:t>262.7?.4:.05});if(t>262.7&&t<264.3)big('3 WINS',610,280,t,262.8);if(t>=264.3&&t<265.5)big('BOTTOM',610,280,t,264.4);if(t>=265.5)big('THEN BACK UP',600,180,t,265.7);cr('Photo, 2014: Maqivi, CC BY-SA 3.0',t,261.6)},{k:1});
add(267.1,t=>{ph(I.kerw,t,267,3.3,{z:1.06,dz:-.05,py:1});gray(1,()=>{g.globalAlpha=p(t,267.7,268.3);ph(I.kerw,t,267,3.3,{z:1.06,dz:-.05,py:1,sh:.45});g.globalAlpha=1});big('2016: GONE',920,190,t,268.1);cr('Photo, 2010: Hlebushek, CC BY-SA 4.0',t,267.3)},{k:1});
add(269.9,t=>{red();big('2018',420,230,t,270.0);big('NOT PAID FOR MONTHS',680,150,t,272.3,{c:C});say("SAID THE PLAYERS' UNION",800,54,t,272.6)});
add(274.2,t=>{red();AN(t,960,540,1.14,-.015,[-9,-9,274.9,277.0]);stamp('NO LICENCE',960,690,140,-.07,'#C2101F',t,276.9)});
add(278.3,t=>{gray(1,()=>print_('fclap',t,278.3));big('OVER',640,330,t,279.5);cr(VM,t,278.5)},{c:'fclap',r:.8,k:1});
add(280.8,t=>{red();const q=out(p(t,280.9,281.5));season(960,540+(1-q)*900,1.12,t,285.5,286.4)});
add(287.8,t=>{ph(I.kerw,t,287.8,4,{z:1.1,dz:-.08,py:1});if(t>288.4){bar(800,200,'30,8,8',.85);big(t<289.5?'ONE MAN':'CAN CHANGE HIS MIND',940,150,t,t<289.5?288.5:289.9)}cr('Photo, 2010: Hlebushek, CC BY-SA 4.0',t,288)});
add(291.7,t=>{dark();big("WHAT IF THE OWNER",480,140,t,291.8);big("ISN'T A MAN?",680,210,t,293.0,{c:C})});
add(294.2,t=>{ph(I.tower,t,294.2,3.2,{z:1.04,dz:0,py:-.95,py2:.93});if(t>295.9)big('A GIANT COMPANY',950,130,t,296.0);cr('Photo, 2014: CRCHF, CC BY-SA 3.0',t,294.5)});
// ================= 6c Guangzhou
add(297.1,t=>{clip('guang',1.03,.0);big('GUANGZHOU, 2010',940,140,t,297.9)},{c:'guang',k:1});
add(299.95,t=>{red();const y=io(p(t,300.5,301.3));g.fillStyle='rgba(0,0,0,.25)';g.fillRect(300,620,1320,10);at(960,mix(470,830,y),0,1,()=>{g.save();shadow(24,10);g.fillStyle=C;g.fillRect(-420,-80,840,160);g.restore();T('GUANGZHOU',0,38,104,BEV,K,'center')});stamp('MATCH FIXING SCANDAL',960,300,104,-.03,'#C2101F',t,302.2)});
add(303.2,t=>{ph(I.tower,t,303.2,3.2,{z:1.5,dz:.15,py:.98,px:.1,sh:.1});big(t<304.4?'A PROPERTY COMPANY':'EVERGRANDE',940,t<304.4?120:180,t,t<304.4?303.4:304.45);cr('Photo, 2014: CRCHF, CC BY-SA 3.0',t,303.4)},{k:1});
add(306.4,t=>{ph(I.tianhe,t,306.4,2,{z:2.7,dz:-1.5});cr(TW_.replace('Photo:','Photo, 2023:'),t,306.6)},{k:1});
add(307.9,t=>{red();for(let i=0;i<8;i++){const q=pop(t,308.0+i*.13);if(q>0)cup(225+i*210,500,1.0*q)}big('8 LEAGUE TITLES',850,150,t,308.9)});
add(310.2,t=>{ph(I.seoul,t,310.2,2.3,{z:1.12,dz:.08,sh:.45});for(let i=0;i<2;i++){const q=pop(t,310.4+i*.25);if(q>0)cup(700+i*520,400,2.2*q,'#E9EDF0')}big('2 ASIAN CROWNS',880,140,t,311.2);cr('Photo: Alexchen4836, CC BY-SA 3.0',t,310.4)});
add(313.1,t=>{dark();cup(960,330,1.7*pop(t,314.6));big('MARCELLO LIPPI',690,170,t,313.3);say('WORLD CUP WINNER, AS COACH OF ITALY',820,58,t,314.8)});
add(316.8,t=>{paper();lotus(960,640,1.28,p(t,317.3,321.8));big(t<320?'2020: A NEW STADIUM':'SHAPED LIKE A LOTUS',140,100,t,t<320?317.2:320.3,{c:K});if(t>322.1)big('100,000 SEATS',980,120,t,322.2,{c:R})});
add(323.9,t=>{paper();const sh=Math.sin(t*22)*3*p(t,325.8,326.8);at(sh,0,0,1,()=>lotus(960,430,.72,1));for(let i=0;i<5;i++){const q=out(p(t,324.6+i*.25,325+i*.25));if(q>0)at(960+(i%2?8:-8)+sh*.5,920-i*72+(1-q)*200,0,1,()=>{g.save();g.globalAlpha=q;shadow(14,6,.35);g.fillStyle=i%2?R:RD;g.fillRect(-430,-32,860,64);g.restore();g.globalAlpha=q;T('I OWE YOU',0,18,44,ARC,C,'center',8);g.globalAlpha=1})}big('BORROWED MONEY',120,100,t,325.9,{c:K})});
add(327.0,t=>{const k=p(t,328.6,329.4);gray(k,()=>ph(I.tower,t,327,3.5,{z:1.2,dz:.12,py:.9,sh:.1+.5*k}));if(t>328.3)big("COULDN'T PAY",600,210,t,328.4);cr('Photo, 2014: CRCHF, CC BY-SA 3.0',t,327.2)},{k:1});
add(330.75,t=>{red();big('$300 BILLION',590,270,t,331.3);say('AND MORE',330,66,t,330.9,{sp:6})});
function globe(t,x,y,r){g.save();shadow(50,20,.6);g.fillStyle='#8FB3AE';g.beginPath();g.arc(x,y,r,0,7);g.fill();g.restore();g.save();g.beginPath();g.arc(x,y,r,0,7);g.clip();const L0=60+t*9;g.fillStyle='#EFE0BC';g.strokeStyle='#A58B66';g.lineWidth=1.5;for(const n in GEO_W)for(const q of GEO_W[n]){let any=0;g.beginPath();q.forEach((v,i)=>{const a=(v[0]-L0%360)*Math.PI/180,b=v[1]*Math.PI/180,d=18*Math.PI/180,c=Math.sin(d)*Math.sin(b)+Math.cos(d)*Math.cos(b)*Math.cos(a);if(c>0)any=1;let X=Math.cos(b)*Math.sin(a),Y=Math.cos(d)*Math.sin(b)-Math.sin(d)*Math.cos(b)*Math.cos(a);if(c<0){const m=Math.hypot(X,Y)||1;X/=m;Y/=m}i?g.lineTo(x+X*r,y-Y*r):g.moveTo(x+X*r,y-Y*r)});if(any){g.closePath();g.fill();g.stroke()}}const v=g.createRadialGradient(x-r*.35,y-r*.35,r*.2,x,y,r);v.addColorStop(0,'rgba(255,255,255,.18)');v.addColorStop(1,'rgba(20,10,20,.5)');g.fillStyle=v;g.fillRect(x-r,y-r,2*r,2*r);g.restore()}
add(333.4,t=>{dark();globe(t-333,t>336.6?560:mix(960,960,0),540,400);if(t>336.6){big('$36',560,330,t,337.3,{x:1380,w:800,c:GOLD});say('FROM EACH OF US',700,64,t,336.9,{x:1380,w:800})}else big('EVERYONE ON EARTH',1030,100,t,334.8)});
add(339.15,t=>{red();[['YOU',339.3],['ME',339.75],['EVERY BABY',340.25]].forEach((r,i)=>{if(t>r[1])big(r[0]+'.',360+i*250,190,t,r[1],{c:i==2?C:'#fff'})})},{k:1});
add(341.5,t=>{paper();for(let i=0;i<6;i++){const f=io(p(t,341.7+i*.12,342.5+i*.12));jersey(210+i*300+f*f*1900,540,.6,R,'',{tc:'#fff',r:f*.25})}if(t>342.2)big('THE STARS LEFT',590,180,t,342.25,{c:K})});
add(342.95,t=>{const k=io(p(t,344.3,345.0));if(k<1){paper();lotus(960,640,1.28,1)}if(k>0){g.save();g.beginPath();g.rect(0,H*(1-k),W,H*k);g.clip();ph(I.gzsite,t,344.3,3,{z:1.03,dz:.07});g.restore();if(k>=1){cr(TW_,t,345.0);g.save();shadow(16,6,.6);label('MARCH 2024',60,60,54,K,'#fff',t,345.0);g.restore()}}});
add(346.25,t=>{ph(I.gzsite,t,346.2,3,{z:1.55,dz:.1,px:-.3,py:.1,sh:.42});big('2022: DOWN',600,210,t,347.0);cr(TW_,t,346.4)},{k:1});
add(349.2,t=>{red();if(t<350.9)cal(960,560,1.15,-.02,'JANUARY','2025',t,349.25);else{GU(t,960,540,1.12,.012,[-9,-9,-9,353.0]);}});
add(353.8,t=>{ph(I.seoul,t,353.8,3,{z:1.25,dz:.08,sh:.55});big(t<355.3?'"SORRY."':'CLOSED',620,t<355.3?280:280,t,t<355.3?353.95:355.5);cr('Photo: Alexchen4836, CC BY-SA 3.0',t,354)},{k:1});
add(356.7,t=>{dark();big("IT STILL ISN'T OVER",590,170,t,356.8)});
add(358.7,t=>{ph(I.tower,t,358.7,7,{z:1.25,dz:.15,py:.1,sh:.58});if(t<361.9)big('AUGUST 2026',590,190,t,358.9);else if(t<364.0)big('LIFE IN PRISON',590,200,t,362.5);else big('FOR FRAUD AND OTHER CRIMES',590,120,t,364.1);say('THE FOUNDER OF EVERGRANDE',740,54,t,360.6);cr('Photo, 2014: CRCHF, CC BY-SA 3.0',t,359)});
add(365.2,t=>{red();cal(960,540,1.1,.015,'31 DEC','2026',t,365.3);stamp('BANKRUPT',960,850,150,-.06,'#C2101F',t,369.0)});
add(370.1,t=>{paper();const f=i=>p(t,371.9+i*.05,372.7+i*.05);for(let i=0;i<8;i++){const q=f(i);at(225+i*210,520+q*q*900,q*(i%2?1:-1)*.9,1,()=>cup(0,0,1))}if(t>372.2)big('FAILED THE MONEY CHECK',240,130,t,372.25,{c:R})});
add(373.7,t=>{red();big('STAY AWAY FROM',470,160,t,373.9);big('RICH OWNERS?',680,210,t,374.6,{c:C})});
// ================= 7 the other side
function scale(t,tilt,l,r){paper();const a=tilt;g.save();shadow(20,10,.35);g.fillStyle=K;g.fillRect(950,330,20,560);g.beginPath();g.moveTo(760,930);g.lineTo(1160,930);g.lineTo(1040,870);g.lineTo(880,870);g.fill();g.restore();at(960,330,a,1,()=>{g.fillStyle=K;g.fillRect(-560,-9,1120,18);g.beginPath();g.arc(0,0,26,0,7);g.fill()});for(const k of[-1,1]){const x=960+Math.cos(a)*560*k,y=330+Math.sin(a)*560*k;g.strokeStyle=K;g.lineWidth=5;g.beginPath();g.moveTo(x,y);g.lineTo(x-190,y+330);g.moveTo(x,y);g.lineTo(x+190,y+330);g.stroke();g.fillStyle=k<0?G:R;g.fillRect(x-250,y+330,500,120);T(k<0?l:r,x,y+412,fit(k<0?l:r,ARC,66,460),ARC,'#fff','center')}}
add(376.0,t=>{scale(t,-.13*io(p(t,377.0,378.2))*Math.cos((t-378.2)*2.2*(t>378.2))*1,'THE GOOD DAYS','THE BILL')});
add(381.3,t=>{ph(I.final,t,381.3,2.6,{z:1.1,dz:.08,sh:.1});big('HAMPDEN',940,150,t,382.1);cr('Photo, 2006: Davy Allan, public domain',t,381.5)},{k:1});
add(383.6,t=>{clip('ecrowd',1.05,.1);big("ETO'O",940,170,t,384.8);cr(VG,t,383.8)},{c:'ecrowd',o:0,k:1});
add(385.9,t=>{ph(I.seoul,t,385.9,3,{z:1.06,dz:.1,px:.2});big('CHAMPIONS OF ASIA',940,140,t,387.1);cr('Photo: Alexchen4836, CC BY-SA 3.0',t,386.1)},{k:1});
add(388.6,t=>{print_('fsing',t,388.6,{h:760,y:430});big('WORTH IT?',1000,120,t,390.9);cr(VM,t,388.8)},{c:'fsing',r:.95});
add(392.0,t=>{print_('fclap',t,392,{r:.015,h:760,y:430});big("NOBODY CAN TAKE IT AWAY",1000,100,t,392.5);cr(VM,t,392.2)},{c:'fclap',r:1,k:1});
add(394.4,t=>{clip('blue',1.03,.35);big('PLENTY ARE FINE',590,180,t,396.0)},{c:'blue',r:1});
add(397.8,t=>{ph(I.bridge,t,397.8,4.2,{z:1.0,dz:.06,px:-.72,px2:-.3,sh:t>399.6?.25:.05});if(t>398.9)big(t<400.9?'NEW OWNERS, 2022':'STILL THERE',250,130,t,t<400.9?399.0:400.95);cr('Photo: Boaventuravinicius, CC BY 4.0',t,398)},{k:1});
add(402.0,t=>{paper();[['TELEVISION',403.4,R],['TICKETS',404.0,K],['SPONSORS',404.75,G],['SOMEBODY WHO WANTS TO BUY IT',406.6,DIM]].forEach((r,i)=>{const q=out(p(t,r[1],r[1]+.35));if(q<=0)return;g.save();shadow(18,8,.3);g.fillStyle=r[2];g.fillRect(300,180+i*195,1320*q,150);g.restore();if(q>.6)T(r[0],960,283+i*195,fit(r[0],ARC,84,1220),ARC,'#fff','center',2)})});
add(408.5,t=>{red();big('THE OWNER ALONE',480,170,t,408.9);big("ISN'T THE PROBLEM",690,170,t,409.7,{c:C})});
add(411.6,t=>{gray(p(t,417.2,417.5),()=>clip('money',1.05,.4,'60,4,12'));if(t<415.3)big('SPENDING AS IF IT NEVER STOPS',590,110,t,413.0);else if(t<417.1)big('WITH NOTHING READY',590,160,t,415.4);else big('FOR THE DAY IT STOPS',590,160,t,417.15)},{c:'money',r:.75,fz:417.35});
add(418.3,t=>{red();const L=[[GR,430,'ILLNESS',419.2],[AN,960,'PULLED BACK',421.3],[GU,1490,'FELL APART',423.6]];L.forEach((q,i)=>{q[0](t,q[1],500,.86,(i-1)*.03,[-9,-9,-9,-9]);if(t>q[3])plate(q[2],q[1],915,58,t,q[3],K,i==0?'#fff':'#fff')});if(t>425){g.fillStyle=`rgba(30,4,8,${.72*p(t,426.7,426.95)})`;g.fillRect(0,0,W,H);big('SAME PLACE',610,230,t,426.9)}});
// ================= 8 the payoff
add(428.5,t=>{red();const ps=[434.4,436.6,438.0,441.5];GR(t,400,540+drop(t,428.5),1.1,0,ps,{hide:0});AN(t,960,540+drop(t,428.8),1.1,0,ps);GU(t,1520,540+drop(t,429.1),1.1,0,ps);if(t>434.2){const i=t<436.5?0:t<437.9?1:t<440.0?2:3;g.save();g.globalAlpha=.9;g.strokeStyle=GOLD;g.lineWidth=7;g.beginPath();g.roundRect(120,540+(i*95-46)*1.1,1680,100,20);g.stroke();g.restore()}});
add(443.0,t=>{const X=map('uk',t,[[442.9,-3,54.4,120],[443.2,-1.8,52.6,195,1]],{England:R});big('NOW, ENGLAND',610,190,t,443.6)});
add(444.8,t=>{const k=p(t,447.8,448.6);doc(I.rep1,t,[[444.8,909,1286,.52],[446.4,909,960,.95]],[]);srcD('INDEPENDENT FOOTBALL REGULATOR, STATE OF THE GAME, DRAFT REPORT, OCTOBER 2026',t,445.4)});
const G112=(t,t0,d,k,o)=>grid(112,16,195,270,102,112,1.06,t,t0,d,k,o);
add(449.3,t=>{paper();G112(t,1e9,1,0,{in:449.6,step:.016});big('112 CLUBS',170,130,t,450.4,{c:K})});
add(455.2,t=>{dark();big('IF THE OWNER STOPPED PAYING',450,110,t,455.4);big('HOW LONG?',680,260,t,457.2,{c:GOLD})});
add(458.9,t=>{paper();G112(t,459.2,2.2,74);if(t<460.7)big('2 OUT OF 3',170,130,t,459.1,{c:'#C2101F'});else big('NOT PAST 90 DAYS',170,120,t,460.8,{c:'#C2101F'});src('66% OF 112 CLUBS. CLUBS ANSWERED FOR THEMSELVES. SOURCE: IFR REPORT, PAGE 24',t,460)});
add(463.5,t=>{paper();const k=io(p(t,463.9,466.3)),x0=230,x1=1690;big('90 DAYS',330,210,t,463.6,{c:K});g.fillStyle=EMP;g.fillRect(x0,560,x1-x0,90);g.fillStyle=R;g.fillRect(x0,560,(x1-x0)*k,90);for(let i=0;i<=90;i+=10){g.fillStyle=K;g.fillRect(x0+(x1-x0)*i/90-2,540,4,130)}T('FIRST GAME',x0,750,56,ARC,K);if(t>465.7)sm('MIDDLE OF NOVEMBER',750,56,'#C2101F',t,465.7,{x:x1,al:'right'});for(const q of[[0,'AUG'],[.3,'SEPT'],[.62,'OCT'],[.9,'NOV']])T(q[1],x0+(x1-x0)*q[0]+70,840,44,ARC,DIM,'center',3)});
add(467.1,t=>{paper();grid(112,16,195,270,102,112,1.06,t,467.2,1.6,32);big(t<469.3?'ALMOST 3 IN 10':'NOT PAST 30 DAYS',170,120,t,t<469.3?467.5:469.35,{c:'#C2101F'});src('29% OF 112 CLUBS. SOURCE: IFR REPORT, PAGE 24',t,468)});
add(470.45,t=>{paper();grid(20,5,480,370,240,165,2.05,t,473.4,1.2,6,{in:470.6,step:.03});big('THE PREMIER LEAGUE',180,120,t,471.0,{c:K});src('20 CLUBS. ABOUT 30% SAID UNDER 90 DAYS. SOURCE: IFR REPORT, CHART 3.2.5',t,474)});
add(475.1,t=>{doc(I.rep96,t,[[475,909,1650,.62],[476.3,800,1745,.95]],[]);srcD('IFR, STATE OF THE GAME, DRAFT REPORT 2026, PAGE 96',t,475.4);plate('THE CLUBS SAID IT',1360,985,64,t,479.0,'#C2101F')});
// ================= 9 the twist
add(480.7,t=>{red();const k=io(p(t,481.2,482.1))*150;GR(t,960,440,.98,0,[-9,-9,-9,-9],{tear:k});if(t>483.5)big('TWO ARE PLAYING AGAIN',1000,120,t,483.9)});
add(485.6,t=>{ph(I.arena,t,485.6,7,{z:1.06,dz:.14,py:.2,sh:.3});if(t<488.6)big('2024',610,300,t,486.0);else if(t<492.5)big("ANZHI'S NAME RETURNS",590,140,t,488.8);cr('Photo, 2014: Maqivi, CC BY-SA 3.0',t,485.9)});
add(492.5,t=>{ladderLow(t)});
function ladderLow(t){paper();SHL.forEach((r,i)=>{g.save();shadow(16,8,.28);g.fillStyle=i==0?R:EMP;g.fillRect(420,r[1],1080,110);g.restore();T(r[0],960,r[1]+76,56,ARC,i==0?'#fff':'#8d7551','center',2)});const q=pop(t,493.6);if(q>0)at(960,820-10,0,q,()=>{g.save();shadow(16,8,.4);g.fillStyle='#F2C528';g.fillRect(-170,-96,340,88);g.restore();T('ANZHI',0,-32,62,BEV,K,'center')});if(t>496.2)big("A LONG WAY FROM ETO'O",150,92,t,496.3,{c:K})}
const SHL=[['REGIONAL LEAGUE',820],['',600],['THE TOP LEAGUE, 2013',300]];
add(497.8,t=>{ph(I.raysign,t,497.8,7.6,{z:1.06,dz:.12,sh:.38});if(t<499.4)big('AND GRETNA?',600,210,t,498.0);else if(t<502.9)big('SUMMER 2008',600,190,t,499.6);else big('FANS STARTED A NEW CLUB',600,130,t,503.5);cr('Photo, 2006: Officially Mr X, CC BY-SA 4.0',t,498.1)});
add(505.5,t=>{red();club(960,540+drop(t,505.5),1.12,-.02,'GRETNA 2008','SCOTLAND',t,[],{hc:G,hide:1});stamp('NO MILLIONAIRE',960,640,120,-.05,G,t,508.2)});
add(509.1,t=>{ph(I.ray,t,509.1,4.2,{z:1.03,dz:.12});bar(830,180,'24,6,8',.78*p(t,509.9,510.2));big(t<511.9?'RAYDALE PARK':'STILL THEIR HOME',955,140,t,t<511.9?510.3:512.0);cr('Photo, 2009: Michael Graham, CC BY-SA 2.0',t,509.4)});
add(513.3,t=>{red();const k=150*(1-io(p(t,517.0,518.2)));GR(t,960,440,.98,0,[-9,-9,-9,-9],{tear:k>.5?k:0,tape:p(t,518.2,518.8)});if(t<516)big('ITS BEST 3 YEARS',1000,120,t,514.9)});
add(519.1,t=>{clip('fansa',1.05,.35,'60,4,12');big('THE ONES BUYING TICKETS',590,140,t,519.9)},{c:'fansa',o:30,r:.9});
// ================= 10 the ending
add(521.5,t=>{ph(I.final,t,521.5,5.3,{z:1.04,dz:.16,sh:t>525?.35+.3*p(t,525,526):.0});if(t>523.6&&t<525)big('A CUP FINAL',930,170,t,523.7);if(t>525.4)big('THEN GONE.',600,230,t,525.5);cr('Photo, 2006: Davy Allan, public domain',t,521.7)},{k:1});
add(526.7,t=>{paper();big('THE CHOICE',170,120,t,527.2,{c:K});const a=pop(t,529.2),b=pop(t,533.9),f=p(t,531.9,532.7);const cd=(x,c,l1,l2,l3)=>at(x,610,0,1,()=>{g.save();shadow(34,16);g.fillStyle=c;g.beginPath();g.roundRect(-400,-330,800,690,26);g.fill();g.restore();T(l1,0,-90,fit(l1,BEV,190,720),BEV,'#fff','center');T(l2,0,50,fit(l2,BEV,110,720),BEV,'#fff','center');T(l3,0,240,fit(l3,ARC,58,720),ARC,C,'center',2)});if(a>0)at(0,(1-Math.min(1,a))*600,0,1,()=>cd(500,R,'10','AMAZING YEARS',f>0?'THEN MAYBE NOTHING':''));if(b>0)at(0,(1-Math.min(1,b))*600,0,1,()=>cd(1420,G,'SMALL','AND SAFE','FOR THE REST OF YOUR LIFE'));if(t>537.6){const q=pop(t,537.7);at(960,600,0,q,()=>{g.save();shadow(24,10);g.fillStyle=K;g.beginPath();g.arc(0,0,100,0,7);g.fill();g.restore();T('OR',0,30,82,BEV,'#fff','center')})}});
add(538.9,t=>{red();bubble(740,400,1000,'WHICH ONE?',pop(t,539.0),'#fff',K,1);bubble(1180,690,1000,'AND YOUR CLUB?',pop(t,540.0),K,'#fff',0)});
add(541.25,t=>{red();const d=out(p(t,542.2,543.0));ticket(930-20*d,400,-.03,1-.04*d,d*150,['3 CLUBS','DIED','THE SAME WAY']);big("I'LL SEE YOU BEYOND ROW Z",880,120,t,542.4);const f=p(t,547.0,547.8);if(f>0){g.fillStyle=`rgba(20,0,4,${f})`;g.fillRect(0,0,W,H)}});
SC.sort((a,b)=>a[0]-b[0]);
const STILL=s=>!/clip\(|doc\(|print_|ph\(|map\(/.test(s[1].toString());
draw=t=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';const i=sceneAt(t),s=SC[i],e=i&&!s[2].k?io(p(t,s[0],s[0]+TR)):1;
  if(e<1){g.save();if(STILL(SC[i-1])){g.translate(960,300);g.scale(1.03,1.03);g.translate(-960,-300)}SC[i-1][1](t,SC[i-1][0]);g.restore();g.globalAlpha=1;g.filter='none'}
  g.save();if(e<1){const k=i%3;g.translate(k==1?(1-e)*W:0,k==0?(1-e)*H:k==2?-(1-e)*H:0);g.beginPath();g.rect(0,0,W,H);g.clip()}const n=SC[i+1]?SC[i+1][0]:DUR,z=1+(STILL(s)?.03*Math.min(1,(t-s[0])/(n-s[0])):0);g.translate(960,300);g.scale(z,z);g.translate(-960,-300);s[1](t,s[0]);g.restore()};
