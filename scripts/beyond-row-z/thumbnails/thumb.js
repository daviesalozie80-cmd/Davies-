// three thumbnails, drawn at 1920x1080. draw(1), draw(2), draw(3)
const line=(s,x,y,z,c,o=30,al='left')=>{g.font=`${z}px ${BEV}`;g.save();g.textAlign=al;g.lineJoin='round';g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=30;g.shadowOffsetY=12;g.strokeStyle='#2a0509';g.lineWidth=o;g.strokeText(s,x,y);g.shadowColor='transparent';g.fillStyle=c;g.fillText(s,x,y);g.restore()};
const Y='#FFD21F',BLT='#A3212F';
const grad=(y0,y1,c0,c1)=>{const v=g.createLinearGradient(0,y0,0,y1);v.addColorStop(0,c0);v.addColorStop(1,c1);g.fillStyle=v;g.fillRect(0,0,W,H)};
// person with a light edge so the head stands out
const who=(im,x,y,h,col='#fff')=>{const w=h*im.width/im.height;g.save();g.shadowColor=col;g.shadowBlur=46;g.drawImage(im,x,y,w,h);g.shadowBlur=22;g.drawImage(im,x,y,w,h);g.restore();g.drawImage(im,x,y,w,h)};
const signBg=(x,y,w)=>{g.fillStyle='#A3212F';g.fillRect(0,0,W,H);const im=I.signred;g.save();g.drawImage(im,x,y,w,w*im.height/im.width);g.restore()};
// the old ticket: cream paper, two notches, a torn-off line, red words
const tk=(s,x,y,w,h,z,r)=>at(x,y,r,1,()=>{const q=34;g.save();g.shadowColor='rgba(0,0,0,.55)';g.shadowBlur=34;g.shadowOffsetY=16;g.fillStyle='#F8E9C6';g.beginPath();g.moveTo(-w/2,-h/2);g.lineTo(w/2,-h/2);g.lineTo(w/2,-q);g.arc(w/2,0,q,-Math.PI/2,Math.PI/2,true);g.lineTo(w/2,h/2);g.lineTo(-w/2,h/2);g.lineTo(-w/2,q);g.arc(-w/2,0,q,Math.PI/2,-Math.PI/2,true);g.closePath();g.fill();g.restore();
  g.strokeStyle=R;g.lineWidth=6;g.beginPath();g.moveTo(-w/2+50,-h/2+18);g.lineTo(w/2-50,-h/2+18);g.moveTo(-w/2+50,h/2-18);g.lineTo(w/2-50,h/2-18);g.stroke();T(s,0,z*.36,z,BEV,R,'center')});
draw=n=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';
 if(n==1){signBg(-350,-395,2600);grad(400,638,'rgba(110,14,28,0)','rgba(110,14,28,1)');who(I.bcut,930,20,1370);
  line("HE'S LEAVING",60,745,142,'#fff');tk("£1.6BN ISN'T",690,925,1290,250,154,-.02)}
 if(n==2){const im=I.aer,z=2.55,dx=-330,dy=-165;g.save();g.filter='contrast(1.15) brightness(.62) sepia(1) hue-rotate(-42deg) saturate(2.9)';g.drawImage(im,dx,dy,im.width*z,im.height*z);g.restore();
  const cx=965,cy=680,el=(a,b)=>{g.beginPath();g.ellipse(cx,cy,a,b,.13,0,7)};g.save();g.globalCompositeOperation='overlay';g.fillStyle='#19E05A';el(415,152);g.fill();g.restore();g.save();g.globalAlpha=.5;g.fillStyle='#12B84A';el(415,152);g.fill();g.restore();
  g.save();g.shadowColor=Y;g.shadowBlur=60;g.strokeStyle=Y;g.lineWidth=20;el(470,192);g.stroke();g.stroke();g.restore();
  grad(0,560,'rgba(125,16,32,.97)','rgba(125,16,32,0)');line("THEY CAN'T",960,175,170,'#fff',34,'center');tk('TAKE THIS',960,325,1160,230,152,-.015);
  g.save();g.shadowColor='rgba(0,0,0,.7)';g.shadowBlur=24;g.strokeStyle='#fff';g.fillStyle='#fff';g.lineWidth=34;g.lineCap='round';g.beginPath();g.moveTo(1790,410);g.quadraticCurveTo(1750,660,1400,690);g.stroke();g.beginPath();g.moveTo(1270,700);g.lineTo(1412,610);g.lineTo(1424,768);g.closePath();g.fill();g.restore();
  at(400,965,-.03,1,()=>{g.save();shadow(30,14);g.fillStyle=BLT;g.fillRect(-330,-75,660,150);g.restore();T('STAMFORD BRIDGE',0,21,58,ARC,'#fff','center')})}
 if(n==3){signBg(0,-330,2500);grad(430,664,'rgba(110,14,28,0)','rgba(110,14,28,1)');who(I.bcut,-190,170,1050);who(I.wcut,1180,150,1020);
  line('NEW FACE',960,785,150,'#fff',32,'center');tk('SAME DEBT',960,935,1240,240,156,-.02)}
};
const need=()=>[];
