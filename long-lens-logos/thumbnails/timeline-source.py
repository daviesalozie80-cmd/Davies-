S="/tmp/claude-0/-home-user-Davies-/f347e07b-bc48-530a-aebb-ec6e6f22efe8/scratchpad"
Y="#F5B700"
panels=""
crash=[("1929",[0.55,0.45,0.35,0.28,0.2,0.92]),("2008",[0.6,0.5,0.42,0.3,0.25,0.95]),("2020",[0.5,0.42,0.38,0.3,0.22,0.9])]
for i,(yr,pts) in enumerate(crash):
    x0=40+i*205; w=190; top=60; h=470
    panels+=f'<rect x="{x0}" y="{top}" width="{w}" height="{h}" fill="url(#pg)" stroke="#2c2c2c"/>'
    # stylised rise then crash
    xs=[x0+15+j*(w-30)/(len(pts)-1) for j in range(len(pts))]
    ys=[top+40+p*(h-120) for p in pts]
    d="M"+" L".join(f"{x:.0f},{y:.0f}" for x,y in zip(xs,ys))
    panels+=f'<path d="{d}" fill="none" stroke="#d9d4c7" stroke-width="7" stroke-linejoin="round"/>'
    panels+=f'<path d="M{xs[-2]:.0f},{ys[-2]:.0f} L{xs[-1]:.0f},{ys[-1]:.0f}" stroke="#d9d4c7" stroke-width="7"/>'
    ex,ey=xs[-1],ys[-1]
    import math
    a=math.atan2(ey-ys[-2],ex-xs[-2]);L=34;Wd=20
    tip=(ex+math.cos(a)*14,ey+math.sin(a)*14);b1=(tip[0]-math.cos(a)*L+math.sin(a)*Wd,tip[1]-math.sin(a)*L-math.cos(a)*Wd);b2=(tip[0]-math.cos(a)*L-math.sin(a)*Wd,tip[1]-math.sin(a)*L+math.cos(a)*Wd)
    panels+=f'<path d="M{tip[0]:.0f},{tip[1]:.0f} L{b1[0]:.0f},{b1[1]:.0f} L{b2[0]:.0f},{b2[1]:.0f}Z" fill="#ff3b30"/>'
    cx=x0+w/2
    panels+=f'<circle cx="{cx}" cy="600" r="14" fill="{Y}" stroke="#0B0B0C" stroke-width="4"/>'
    panels+=f'<g><rect x="{cx-70}" y="527" width="140" height="52" fill="{Y}"/><path d="M{cx-12},579 L{cx},592 L{cx+12},579Z" fill="{Y}"/><text x="{cx}" y="567" text-anchor="middle" font-family="Anton" font-size="40" fill="#0B0B0C">{yr}</text></g>'
# debt wall: towering bars
wall=""
for j,(hgt) in enumerate([150,230,330,440,560]):
    x=1010+j*48
    wall+=f'<rect x="{x}" y="{600-hgt}" width="44" height="{hgt}" fill="url(#wg)"/>'
wall+=f'<rect x="1202" y="40" width="44" height="560" fill="{Y}" opacity="0.9"/><rect x="1202" y="40" width="44" height="560" fill="{Y}" filter="url(#gl)" opacity="0.6"/>'
wall+=f'<text x="1240" y="330" font-family="Anton" font-size="44" fill="#0B0B0C" transform="rotate(-90 1240 330)" text-anchor="middle" letter-spacing="8">DEBT</text>'
person='<g fill="#e8e3d6" transform="translate(940,522)"><circle cx="10" cy="7" r="7"/><rect x="2" y="15" width="16" height="30" rx="5"/><rect x="3" y="43" width="6" height="35" rx="3"/><rect x="11" y="43" width="6" height="35" rx="3"/></g>'
html=f'''<html><head><meta charset="utf-8"><style>@font-face{{font-family:Anton;src:url(file://{S}/fonts/Anton-Regular.ttf)}}body{{margin:0}}</style></head><body>
<svg width="1280" height="720" viewBox="0 0 1280 720">
<defs>
<radialGradient id="bg" cx="60%" cy="45%" r="80%"><stop offset="0" stop-color="#1b1b1d"/><stop offset="1" stop-color="#050505"/></radialGradient>
<linearGradient id="pg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2722"/><stop offset="1" stop-color="#121212"/></linearGradient>
<linearGradient id="wg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a6a6a"/><stop offset="1" stop-color="#222"/></linearGradient>
<filter id="gl" x="-100%" y="-20%" width="300%" height="140%"><feGaussianBlur stdDeviation="16"/></filter>
<filter id="noise"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2"/><feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0.06 0"/></filter>
</defs>
<rect width="1280" height="720" fill="url(#bg)"/>
{panels}
{wall}
<rect x="0" y="594" width="1200" height="12" fill="{Y}"/>
<rect x="0" y="594" width="1200" height="12" fill="{Y}" filter="url(#gl)" opacity="0.5"/>
{person}
<text x="740" y="330" font-family="Anton" font-size="230" fill="{Y}" letter-spacing="4">YOU</text>
<path d="M850,350 C860,420 900,460 935,500" fill="none" stroke="{Y}" stroke-width="10" stroke-linecap="round"/>
<path d="M918,498 L948,520 L948,482Z" fill="{Y}"/>

<g transform="translate(46,8) scale(0.3)" fill="{Y}"><rect x="32" y="4" width="40" height="34" rx="7"/><rect x="128" y="4" width="40" height="34" rx="7"/><rect x="22" y="30" width="60" height="96" rx="14"/><rect x="118" y="30" width="60" height="96" rx="14"/><circle cx="52" cy="124" r="46"/><circle cx="148" cy="124" r="46"/><rect x="76" y="46" width="48" height="52" rx="8"/><g fill="none" stroke="#0B0B0C" stroke-width="10"><circle cx="52" cy="124" r="28"/><circle cx="148" cy="124" r="28"/></g></g>
<rect width="1280" height="720" filter="url(#noise)"/>
</svg></body></html>'''
open(S+"/thumb-timeline.html","w").write(html)
