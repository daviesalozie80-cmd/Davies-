// three thumbnails, 1920x1080: ticket red, one engraved picture, one big word with a question mark
const bg=()=>{const v=g.createRadialGradient(960,560,100,960,560,1200);v.addColorStop(0,'#B92536');v.addColorStop(1,'#8A1626');g.fillStyle=v;g.fillRect(0,0,W,H)};
const word=(s,y,z)=>{g.font=`${z}px ${BEV}`;const w=g.measureText(s).width,q=g.measureText('?').width,x=960-(w+q)/2;g.save();g.textAlign='left';g.shadowColor='rgba(40,0,6,.55)';g.shadowBlur=26;g.shadowOffsetY=12;g.fillStyle='#fff';g.fillText(s,x,y);g.fillStyle='#FFC83D';g.fillText('?',x+w,y);g.restore()};
const eng=(im,x,y,h)=>{const w=h*im.width/im.height;g.save();g.shadowColor='rgba(40,0,6,.5)';g.shadowBlur=50;g.imageSmoothingQuality='high';g.drawImage(im,x-w/2,y,w,h);g.restore()};
draw=n=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';bg();
 if(n==1){eng(I.beng,915,225,1360);word('£1.6BN',275,310)}
 if(n==2){eng(I.beng,915,225,1360);word('LEAVING',262,275)}
 if(n==3){eng(I.weng,1370,262,1010);eng(I.beng,560,262,1180);word('WHOSE',255,275)}
};
const need=()=>[];
