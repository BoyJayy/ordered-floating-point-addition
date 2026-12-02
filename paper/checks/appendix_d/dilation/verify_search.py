"""Compile both certifiers with warnings; run exclusions and positive controls."""
import json
from pathlib import Path
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
CASES=[(3,8,False),(3,9,True),(4,6,False),(4,7,True),(6,6,False)]


def main():
    report={}
    with tempfile.TemporaryDirectory() as tmp:
        for name in ('exact_six','exact_anchored'):
            exe=str(Path(tmp)/name)
            cmd=['clang++','-O3','-Wall','-Wextra','-pedantic','-std=c++17',str(HERE/(name+'.cpp')),'-o',exe]
            subprocess.run(cmd, check=True)
            for k,depth,expected in CASES:
                args=(depth,k) if name=='exact_six' else (k,depth)
                result=subprocess.run([exe,*map(str,args)],check=True,text=True,capture_output=True)
                lines=result.stdout.splitlines()
                assert f'reachable {int(expected)}' in lines,(name,k,depth,lines)
                report[f'{name}_K{k}_m{depth}']=lines
    (HERE/'search.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS',len(report),'exact-depth checks')


if __name__=='__main__':
    main()
