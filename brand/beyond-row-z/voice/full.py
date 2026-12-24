import sys,json,re;from vo import *
T=open('/home/user/Davies-/scripts/beyond-row-z/01-chelsea-debt-narration.txt').read()
parts=re.split(r'\n\n(?=Chapter \d)',T);i=int(sys.argv[1]);k=engine()
a,m=render(k,parts[i],{'bm_george':.6,'bm_fable':.4});sf.write(f'full/p{i}.wav',a,SR);json.dump(m,open(f'full/p{i}.json','w'),ensure_ascii=False);print(i,parts[i][:30].split('\n')[0],round(len(a)/SR,1),flush=True)
