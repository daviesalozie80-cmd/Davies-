// three thumbnails, drawn at 1920x1080. draw(1), draw(2), draw(3)
const line=(s,x,y,z,c,o=30,al='left')=>{g.font=`${z}px ${BEV}`;g.save();g.textAlign=al;g.lineJoin='round';g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=30;g.shadowOffsetY=12;g.strokeStyle='#0b0d1c';g.lineWidth=o;g.strokeText(s,x,y);g.shadowColor='transparent';g.fillStyle=c;g.fillText(s,x,y);g.restore()};
const Y='#FFD21F',BLT='#1447C0';
const grad=(y0,y1,c0,c1)=>{const v=g.createLinearGradient(0,y0,0,y1);v.addColorStop(0,c0);v.addColorStop(1,c1);g.fillStyle=v;g.fillRect(0,0,W,H)};
// person with a light edge so the head stands out
const who=(im,x,y,h,col='#fff')=>{const w=h*im.width/im.height;g.save();g.shadowColor=col;g.shadowBlur=46;g.drawImage(im,x,y,w,h);g.shadowBlur=22;g.drawImage(im,x,y,w,h);g.restore();g.drawImage(im,x,y,w,h)};
const signBg=(x,y,w)=>{g.fillStyle='#0E3FA8';g.fillRect(0,0,W,H);const im=I.signbig;g.save();g.filter='hue-rotate(-14deg) saturate(1.35) brightness(1.18) contrast(1.08)';g.drawImage(im,x,y,w,w*im.height/im.width);g.restore()};
draw=n=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';
 if(n==1){signBg(-350,-395,2600);grad(400,638,'rgba(9,22,74,0)','rgba(9,18,60,.97)');who(I.bcut,930,20,1370);
  line("HE'S LEAVING",50,760,142,'#fff');line("£1.6BN ISN'T",50,975,176,Y,34)}
 if(n==2){const im=I.aer,z=2.55,dx=-330,dy=-215;g.save();g.filter='contrast(1.15) brightness(.75)';g.drawImage(im,dx,dy,im.width*z,im.height*z);g.restore();
  const cx=965,cy=630,el=(a,b)=>{g.beginPath();g.ellipse(cx,cy,a,b,.13,0,7)};g.save();g.globalCompositeOperation='overlay';g.fillStyle='#19E05A';el(415,152);g.fill();g.restore();g.save();g.globalAlpha=.5;g.fillStyle='#12B84A';el(415,152);g.fill();g.restore();
  g.save();g.shadowColor=Y;g.shadowBlur=60;g.strokeStyle=Y;g.lineWidth=20;el(470,192);g.stroke();g.stroke();g.restore();
  grad(0,560,'rgba(9,18,60,.95)','rgba(9,18,60,0)');line("THEY CAN'T",960,175,180,'#fff',34,'center');line('TAKE THIS',960,375,196,Y,34,'center');
  g.save();g.shadowColor='rgba(0,0,0,.7)';g.shadowBlur=24;g.strokeStyle='#fff';g.fillStyle='#fff';g.lineWidth=34;g.lineCap='round';g.beginPath();g.moveTo(1780,360);g.quadraticCurveTo(1740,610,1400,640);g.stroke();g.beginPath();g.moveTo(1270,650);g.lineTo(1412,560);g.lineTo(1424,718);g.closePath();g.fill();g.restore();
  at(400,965,-.03,1,()=>{g.save();shadow(30,14);g.fillStyle=BLT;g.fillRect(-330,-75,660,150);g.restore();T('STAMFORD BRIDGE',0,21,58,ARC,'#fff','center')})}
 if(n==3){signBg(0,-330,2500);grad(430,664,'rgba(9,22,74,0)','rgba(9,18,60,.97)');who(I.bcut,-190,170,1050);who(I.wcut,1180,150,1020);
  line('NEW FACE',960,820,150,'#fff',32,'center');line('SAME DEBT',960,1005,176,Y,34,'center')}
};
const need=()=>[];
