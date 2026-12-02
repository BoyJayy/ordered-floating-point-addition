import json
from pathlib import Path

phi=(0,5,2,0,4,1,0,3)
edges=[]
for residue in range(8):
    for delta in range(-4,5):
        target=(residue+delta)%8
        if delta==4 and not (residue==4 and target==0):
            continue
        if delta==3 and target%4!=0:
            continue
        edges.append((residue,delta,target,3*delta+phi[target]-phi[residue]))
maximum=[max(e[-1] for e in edges if e[0]==r) for r in range(8)]
first=max(e[-1] for e in edges if e[0]==4 and e[1]!=4)
last=max(e[-1] for e in edges if e[2]==0 and e[1]<=2)
assert max(maximum)==8 and first==2 and last==6
Path(__file__).with_name('charge_certificate.json').write_text(json.dumps(dict(potential=phi,maximum_charge_by_source_residue=maximum,first=first,last=last),indent=2)+'\n')
print(maximum,first,last)
