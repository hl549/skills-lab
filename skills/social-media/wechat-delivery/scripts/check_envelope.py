import argparse, json, math
from pathlib import Path

def check(plan):
    if any(type(plan[k]) is not int or plan[k] < 1 for k in ('measured_message_limit','measured_char_limit')): raise ValueError('limits must be positive integers')
    overhead=plan.get('additional_transport_units',0)
    if type(overhead) is not int or overhead < 0: raise ValueError('overhead must be a nonnegative integer')
    if not isinstance(plan.get('messages'),list): raise ValueError('messages must be a list')
    limit=min(6,plan['measured_message_limit']); cap=min(2000,plan['measured_char_limit'])
    if not isinstance(limit,int) or not isinstance(cap,int) or limit<1 or cap<1: raise ValueError('positive measured limits required')
    units=0
    for item in plan['messages']:
        if item['kind']=='text':
            if not isinstance(item['text'],str) or not item['text']:raise ValueError('empty text')
            units+=math.ceil(len(item['text'])/cap)
        elif item['kind']=='attachment':
            p=Path(item['path'])
            if not p.is_file() or p.stat().st_size==0:raise ValueError('missing/empty attachment')
            units+=1
        else:raise ValueError('unknown unit kind')
    units+=overhead
    if units<1 or units>limit:raise ValueError(f'{units} units exceeds allowed {limit} or is empty')
    if not plan.get('measurement_date') or plan.get('count_unit')!='python-characters':raise ValueError('measure adapter units first; this checker counts Python characters')
    return {'gate':'within-configured-envelope','units':units,'budget':limit,'measurement_date':plan['measurement_date'],'delivery':'not-sent'}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('plan');a=ap.parse_args()
    try: print(json.dumps(check(json.loads(Path(a.plan).read_text()))))
    except (ValueError,KeyError,TypeError) as e:print(json.dumps({'gate':'failed','error':str(e)}));raise SystemExit(1)
