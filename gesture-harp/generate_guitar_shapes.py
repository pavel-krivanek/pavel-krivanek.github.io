"""Generate five-slot voicings from standard six-string guitar tuning.
Common open shapes first; otherwise search compact, root-bass, complete shapes.
The output maps each chord to [physical string index, fret (-1 = muted)] pairs.
"""
import itertools,json
T=(40,45,50,55,59,64)
Q={'maj':[0,4,7],'min':[0,3,7],'7':[0,4,7,10],'maj7':[0,4,7,11],'m7':[0,3,7,10],'dim':[0,3,6],'aug':[0,4,8],'sus4':[0,5,7],'sus2':[0,2,7],'m7b5':[0,3,6,10],'dim7':[0,3,6,9],'6':[0,4,7,9],'9':[0,4,7,10,14],'add9':[0,4,7,14]}
COMMON={(0,'maj'):'x32010',(2,'maj'):'xx0232',(4,'maj'):'022100',(5,'maj'):'133211',(7,'maj'):'320003',(9,'maj'):'x02220',(11,'maj'):'x24442',(2,'min'):'xx0231',(4,'min'):'022000',(9,'min'):'x02210',(0,'7'):'x32313',(2,'7'):'xx0212',(4,'7'):'020100',(7,'7'):'320001',(9,'7'):'x02020',(0,'maj7'):'x32000',(2,'maj7'):'xx0222',(4,'maj7'):'021100',(7,'maj7'):'320002',(9,'maj7'):'x02120',(2,'m7'):'xx0211',(4,'m7'):'020000',(9,'m7'):'x02010',(2,'sus4'):'xx0233',(4,'sus4'):'022200',(9,'sus4'):'x02230',(2,'sus2'):'xx0230',(9,'sus2'):'x02200',(0,'add9'):'x32033'}

def valid(shape,root,classes):
    p=[T[i]+f for i,f in shape if f>=0]
    return p and min(p)%12==root and {n%12 for n in p}==classes

def fingers(fs):
    # A barre can share a fret across higher-fretted strings, not across open/muted strings.
    count=0
    for f in set(fs)-{-1,0}:
        in_group=False
        for x in fs:
            if x<f: in_group=False
            elif x==f and not in_group: count+=1;in_group=True
    return count

def solve(root,q):
    classes={(root+i)%12 for i in Q[q]}
    common=COMMON.get((root,q))
    if common:
        fs=[-1 if x=='x' else int(x) for x in common]
        for omit in (0,5,1,2,3,4) if fs[0]==-1 else (5,0,1,2,3,4):
            a=[(i,f) for i,f in enumerate(fs) if i!=omit]
            if valid(a,root,classes):return a
    best=None
    # Five consecutive strings, with actual frets from the standard tuning.
    for start in (0,1):
        ids=range(start,start+5)
        for low in range(1,13):
            opts=[[-1]+[f for f in [0,*range(low,min(15,low+3)+1)] if (T[i]+f)%12 in classes] for i in ids]
            for fs in itertools.product(*opts):
                shape=list(zip(ids,fs))
                if not valid(shape,root,classes):continue
                n=fingers(fs)
                if n>4:continue
                frets=[f for f in fs if f>0]
                span=max(frets,default=0)-min(frets,default=0)
                # Prefer compact low-position forms, full strings, no interior mutes.
                sounding=[j for j,f in enumerate(fs) if f>=0]
                holes=sum(fs[j]<0 for j in range(min(sounding),max(sounding)+1))
                score=(max(frets,default=0)*1.8+span*.8+n*.5+fs.count(-1)*2.1+holes*2.5+sum(frets)*.11,-fs.count(0),start,fs)
                if best is None or score<best[0]:best=(score,shape)
    if best is None:raise ValueError((root,q))
    return best[1]

def generate():return {f'{r}:{q}':solve(r,q) for r in range(12) for q in Q}
if __name__=='__main__':print(json.dumps(generate(),separators=(',',':')))
