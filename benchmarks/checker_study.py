"""Paired local experiment. No paid API requests. Run with python -m benchmarks.checker_study."""
import json,os,statistics
from pathlib import Path
from backend.app.utils.worker import verify
from verification.reference_models.catalog import catalog

def study():
    rows=[]
    for name,d in catalog.items():
        for variant in ['code','faulty','hiddenFault']:
            if variant not in d: continue
            out=verify(name,d[variant])
            rows.append(dict(circuit=name,variant=variant,compiled=True,samples=len(out['rows']),passed=out['passed'],formal=out['formal']['status'],tools_ms=out['ms'],first_failure=next((r for r in out['rows'] if not r['ok']),None)))
            print(name,variant,out['passed'],out['formal']['status'],flush=True)
    faults=[r for r in rows if r['variant']!='code']
    summary=dict(reference_samples=sum(r['passed'] for r in rows if r['variant']=='code'),faults=len(faults),
                 compiler_rejections=sum(not r['compiled'] for r in faults),
                 simulation_detections=sum(r['passed']!=r['samples'] for r in faults),
                 combined_detections=sum(r['passed']!=r['samples'] or r['formal']=='Counterexample' for r in faults),
                 median_tools_ms=statistics.median(r['tools_ms'] for r in rows))
    print(summary)
    target=Path(os.getenv('RESULTS','benchmarks/results'))/'checker-study.json'
    target.write_text(json.dumps(dict(summary=summary,runs=rows),indent=2))
    assert summary['combined_detections']==len(faults)
    assert all(r['formal'] in ('Bounded pass','Equivalent') and r['passed']==r['samples'] for r in rows if r['variant']=='code')
if __name__=='__main__':study()
