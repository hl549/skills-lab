#!/usr/bin/env python3
"""Editor adapter: copy supplied note content only to memo's editor target."""
import os,pathlib,sys
if len(sys.argv)!=2:raise SystemExit('Expected exactly one editor target; inspect installed memo contract')
source=pathlib.Path(os.environ['NOTE_BODY_FILE']).resolve(strict=True)
target=pathlib.Path(sys.argv[1]).resolve(strict=True)
if source==target:raise SystemExit('source and editor target must differ')
data=source.read_bytes();data.decode('utf-8')
target.write_bytes(data)
if target.read_bytes()!=data:raise SystemExit('editor readback failed')
