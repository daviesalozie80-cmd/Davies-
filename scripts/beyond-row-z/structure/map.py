import html
import base64,sys
# Pass the path of a Bevan font file (npm @fontsource/bevan)
face="@font-face{font-family:Bev;src:url(data:font/any;base64,"+base64.b64encode(open(sys.argv[1],'rb').read()).decode()+")}"
def stop(n,t,tag,who,do,done):
    return f'''<div class="s"><div class="n">{n}</div><div class="c"><div class="h"><b>{t}</b><i>{who}</i></div>{f'<div class="tag">{tag}</div>' if tag else ''}<p>{do}</p><p class="d"><b>Done when:</b> {done}</p></div></div>'''
def stage(l,t,sub):return f'<div class="st"><span>{l}</span><div><b>{t}</b><br>{sub}</div></div>'
W=[('1','The clash','0:00','Write five versions. Keep the one a friend understands at once.'),('2','The danger','0:15','Say what was lost, or could be lost.'),('3','Question and promise','0:30','Ask one question. Promise the payoff. "This is your ticket."'),('4','The person','0:45','Start with the place and the day.'),('5','How it began','1:30','Only what the viewer needs for step one.'),('6','Three steps','2:15','Scene, one number, everyday picture, who paid, next question. One short subscribe line after step two.'),('7','The other side','6:45','Say their best argument as well as they would.'),('8','The payoff','7:45','Show the promised thing on one clear screen.'),('9','The twist','8:45','Say it plainly, in one or two sentences. Then explain.'),('10','The ending','9:30','Back to the person. One easy question. Stop.')]
b=stage('A','CHOOSE','Get the topic right first')
b+=stop(1,'Pick the topic','','BOTH','Use your research method: small channels, Google News and Trends. Bring three topics and score them.','one topic passes all four questions in the structure.')
b+=stop(2,'Say it in one sentence','','BOTH','Finish this: "This video shows how..." Use no money words.','someone who doesn\'t follow football understands it.')
b+=stage('B','FIND','Start from the end, so you know where the story is going')
b+=stop(3,'Find the twist','PART 9','CLAUDE','Look for what most fans believe that the documents don\'t support.','it is true, it has a source, and it makes you say "really?"')
b+=stop(4,'Find the payoff','PART 8','CLAUDE','Choose what we will show: a list, a receipt or a ranking.','it fits on one screen and answers the big question.')
b+=stop(5,'Find the person','PARTS 4 AND 10','BOTH','Look in local news and interviews. Or ask a real fan near you, with permission.','we have a real name, a place, a day, and a source or permission.')
b+=stop(6,'Find the three steps','PART 6','CLAUDE','Use club accounts, official records and trusted news. Put the events in order.','each step has a scene and one number, and is worse than the last.')
b+=stop(7,'Find the other side','PART 7','CLAUDE','Look for the club\'s own words, or an expert who disagrees.','their best argument is written down, with its link.')
b+=stop(8,'Find the beginning','PART 5','CLAUDE','Collect only the dates and names that explain step one.','it can be told in 45 seconds.')
b+=stage('C','WRITE','Now go from the top to the bottom')
b+='<div class="s"><div class="n">9</div><div class="c"><div class="h"><b>Write the ten parts</b><i>CLAUDE</i></div>'+''.join(f'<div class="w"><em>{n}</em><div><b>{t}</b> <small>{m}</small><br>{html.escape(d)}</div></div>' for n,t,m,d in W)+'<p class="d"><b>Done when:</b> the script is about 1,700 words and every part is there.</p></div></div>'
b+=stage('D','TEST','Nothing is recorded until it passes')
b+=stop(10,'Read it aloud and cut','','YOU','Mark every line where you slow down, get lost or feel bored.','you can read it all without stopping to work out a line.')
b+=stop(11,'Check every fact','','CLAUDE','Open each source again. Remove anything we can\'t prove.','every fact has a link and the final check is all yes.')
b+=stage('E','MAKE AND LEARN','Then use the numbers for the next video')
b+=stop(12,'Voice, pictures, video','','BOTH','You make the voiceover and collect the photos. Claude makes the animation and thumbnail.','you have watched it all and said yes.')
b+=stop(13,'Post and measure','','BOTH','Send the YouTube Studio numbers after 48 hours.','we know how many were still watching at 0:45. Our aim is 50%.')
open('structure/map.html','w').write(f'''<!doctype html><meta charset=utf-8><style>{face}
*{{box-sizing:border-box}}body{{margin:0;width:1080px;background:#F4E4C1;color:#221d1a;font:27px/1.38 Arial,sans-serif;padding:56px 54px 60px}}
h1{{font:400 74px/1.05 Bev,Georgia,serif;color:#A3212F;margin:0}}.sub{{margin:14px 0 30px}}
.r{{position:relative}}.r:before{{content:"";position:absolute;left:39px;top:30px;bottom:60px;border-left:7px dashed #A3212F}}
.st{{position:relative;display:flex;gap:24px;align-items:center;background:#A3212F;color:#F4E4C1;padding:18px 26px 18px 14px;margin:34px 0 20px}}.st span{{font:400 52px/1 Bev,Georgia,serif;width:56px;text-align:center}}.st b{{font-size:34px}}
.s{{position:relative;display:flex;gap:26px;margin:18px 0}}.n{{flex:0 0 82px;height:82px;border-radius:50%;background:#F4E4C1;border:6px solid #A3212F;color:#A3212F;font:400 36px/70px Bev,Georgia,serif;text-align:center}}
.c{{flex:1;background:#fffaf0;padding:20px 26px}}.h{{display:flex;justify-content:space-between;align-items:center;font-size:33px}}.h i{{font:bold 21px Arial;border:2px solid #221d1a;padding:3px 12px}}
.tag{{display:inline-block;background:#A3212F;color:#fff;font:bold 21px Arial;padding:5px 12px;margin-top:8px}}p{{margin:9px 0 0}}.d{{border-top:2px solid #e3d2a8;padding-top:9px}}.d b{{color:#A3212F}}
.w{{display:flex;gap:18px;padding:11px 0;border-bottom:2px solid #e3d2a8}}.w em{{font:400 31px/1.2 Bev,Georgia,serif;color:#A3212F;flex:0 0 48px;font-style:normal;text-align:center}}.w small{{color:#7b6a58}}
</style><h1>The map to our script</h1><div class=sub>Beyond Row Z, from video 3. Follow the stops in order. Finish one before you start the next.</div><div class=r>{b}</div>''')
