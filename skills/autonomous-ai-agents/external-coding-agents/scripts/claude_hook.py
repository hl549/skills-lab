"""Read-only PostToolUse lint hook; stdin JSON contract, no automatic repair."""
import json, subprocess, sys
from pathlib import Path

def main():
    try:
        event=json.load(sys.stdin)
        if event.get('hook_event_name')!='PostToolUse' or event.get('tool_name') not in ('Edit','Write'): return 0
        raw=event.get('tool_input',{}).get('file_path')
        if not isinstance(raw,str):raise ValueError('file_path missing')
        root=Path(event['cwd']).resolve(); path=Path(raw)
        path=(root/path).resolve() if not path.is_absolute() else path.resolve()
        if not path.is_relative_to(root) or path.suffix!='.py':return 0
        if not path.is_file():raise ValueError('edited file missing')
        return subprocess.run(['ruff','check','--',str(path)],cwd=root).returncode
    except (ValueError,KeyError,OSError) as exc:print(str(exc),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
