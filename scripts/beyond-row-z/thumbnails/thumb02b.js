// video 2, second try (1 January 2027): Old Trafford instead of a face. Loaded after thumb.js, see make02b.sh
const ot=(x,y,w)=>{const h=w*I.ot.height/I.ot.width;g.save();g.shadowColor='rgba(40,0,6,.5)';g.shadowBlur=50;g.imageSmoothingQuality='high';g.drawImage(I.ot,x-w/2,y,w,h);g.restore()};
draw=n=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';bg();
 if(n==1){ot(960,480,2020);word('£689M',425,395)}
 if(n==2){ot(960,505,2020);g.save();g.shadowColor='rgba(40,0,6,.55)';g.shadowBlur=26;g.shadowOffsetY=12;g.font=`250px ${BEV}`;g.textAlign='center';g.fillStyle='#fff';g.fillText('OLD',960,235);g.restore();word('TRAFFORD',470,262)}
};
