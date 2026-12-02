"""Verify binary p=7 shortest words with all pre-round midpoints excluded."""
from pathlib import Path
import subprocess
import json
from tempfile import TemporaryDirectory
from check_constructions import Format
from check_strict import strict_nearest


HERE=Path(__file__).resolve().parent


def main():
    report={}
    # The unanchored real-operand relaxation may reach targets sooner. Log its
    # results separately. The constrained first step in the theorem is crucial.
    cases=[(3,9),(3,10),(3,11),(3,12),(4,6),(4,7),(6,6)]
    with TemporaryDirectory() as tmp:
        for name in ('exact_six','exact_anchored'):
            exe=str(Path(tmp)/name)
            subprocess.run(['clang++','-O3','-Wall','-Wextra','-pedantic','-std=c++17',str(HERE/(name+'.cpp')),'-o',exe],check=True)
            for k,depth in cases:
                args=[str(depth),str(k),'strict'] if name=='exact_six' else [str(k),str(depth),'72','strict']
                lines=subprocess.run([exe,*args],text=True,capture_output=True,check=True).stdout.splitlines()
                if name=='exact_anchored':
                    expected= int(depth >= (12 if k==3 else 7))
                    assert f'reachable {expected}' in lines,lines
                    if expected:
                        word=[int(x) for x in lines[-1].split(':')[1].split()]
                        assert len(word)==depth
                        f=Format(7,k)
                        ys=[v*f.L for v in range(72,93,4)]
                        for op8 in word:
                            op=op8*f.L//8
                            assert f.operand_ok(op)
                            ys=[strict_nearest(f,y+op) for y in ys]
                            assert all(y is not None for y in ys) and len(set(ys))==6
                        assert ys==[v*f.L for v in range(144,185,8)]
                report[f'{name}_K{k}_m{depth}']=lines
    (HERE/'strict_search.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS',len(report),'tie-free exact-depth queries')


if __name__=='__main__':
    main()
