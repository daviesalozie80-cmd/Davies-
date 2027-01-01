// video 3 thumbnail, 1920x1080, same style as thumb.js (loaded after it, see make03.sh). The shirt badge and adverts stay below the frame.
draw=n=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';bg();eng(I.etoo,1010,335,1760);
 g.save();g.textAlign='center';g.fillStyle='#fff';g.shadowColor='rgba(40,0,6,.55)';g.shadowBlur=26;g.shadowOffsetY=12;g.font=`370px ${BEV}`;g.fillText('€20M',960,308);
 g.font=`190px ${BEV}`;g.fillText('A',700,590);g.textAlign='left';const w=g.measureText('YEAR').width,q=g.measureText('?').width,x=700-(w+q)/2;g.fillText('YEAR',x,790);g.fillStyle='#FFC83D';g.fillText('?',x+w,790);g.restore()};
