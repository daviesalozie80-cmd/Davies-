// video 3 thumbnail, 1920x1080, same style as thumb.js (loaded after it, see make03.sh). The shirt badge and adverts stay below the frame.
const edge=(im,x,y,h)=>{const w=h*im.width/im.height;g.save();g.imageSmoothingQuality='high';g.filter='drop-shadow(0 0 5px #fff) drop-shadow(0 0 3px #fff) drop-shadow(0 10px 30px rgba(40,0,6,.6))';g.drawImage(im,x-w/2,y,w,h);g.restore()};
draw=n=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';bg();edge(I.etoo,1010,280,1900);
 g.save();g.textAlign='center';g.fillStyle='#fff';g.shadowColor='rgba(40,0,6,.55)';g.shadowBlur=26;g.shadowOffsetY=12;g.font=`340px ${BEV}`;g.fillText('€20M',730,290);
 g.font=`190px ${BEV}`;g.fillText('A',660,560);g.textAlign='left';const w=g.measureText('YEAR').width,q=g.measureText('?').width,x=665-(w+q)/2;g.fillText('YEAR',x,760);g.fillStyle='#FFC83D';g.fillText('?',x+w,760);g.restore()};
