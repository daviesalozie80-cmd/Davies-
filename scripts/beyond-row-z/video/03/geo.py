# geo.py SUBUNITS_10m.geojson SUBUNITS_50m.geojson out.js : map outlines for film.js (Natural Earth, public domain)
import json,sys
def rings(g):return [p[0] for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']])]
def clean(r,d,eps):
    o=[]
    for x,y in r:
        q=[round(x,d),round(y,d)]
        if not o or abs(q[0]-o[-1][0])+abs(q[1]-o[-1][1])>eps:o.append(q)
    return o
def area(r):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1])))/2
a,b,out=sys.argv[1:];U={};E={}
for f in json.load(open(a))['features']:
    P=f['properties']
    if P['ADMIN'] in('United Kingdom','Ireland','Isle of Man'):
        R=[clean(r,3,.012) for r in rings(f['geometry']) if area(r)>.004]
        U.setdefault(P['SUBUNIT'],[]).extend(R)
for f in json.load(open(b))['features']:
    P=f['properties']
    for r in rings(f['geometry']):
        xs=[q[0] for q in r];ys=[q[1] for q in r]
        if max(xs)<-15 or min(xs)>150 or max(ys)<5 or area(r)<.15:continue
        E.setdefault(P['ADMIN'],[]).append(clean(r,2,.06))
open(out,'w').write('const GEO_UK='+json.dumps(U,separators=(',',':'))+';const GEO_W='+json.dumps(E,separators=(',',':'),ensure_ascii=False)+';')
