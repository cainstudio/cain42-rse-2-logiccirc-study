#!/bin/bash
# Full offline check. Writes only to a temporary folder.
set -eu; cd "$(dirname "$0")"; export PYTHONDONTWRITEBYTECODE=1; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
sha256sum --quiet -c SHA256SUMS; echo "file hashes match"
n=$(git ls-files 2>/dev/null | grep -vxc SHA256SUMS || true); [ "${n:-0}" = 0 ] || [ "$n" = "$(wc -l < SHA256SUMS)" ] || { echo "a file is not listed in SHA256SUMS"; exit 1; }
python3 rse2/verifier/verify_rse2_offline.py > "$T/v.txt"; tail -n 1 "$T/v.txt"; grep -q '"passed": 9, "total": 9' "$T/v.txt"
cp -r . "$T/c"; cd "$T/c"; python3 rse2/experiments/run_rse2.py > /dev/null
python3 - "$OLDPWD" <<'P'
import json,sys
f=lambda p:[{k:v for k,v in json.loads(l).items() if k!='cpu_s'} for l in open(p+'/rse2/raw/rse2_rows.jsonl')]
a,b=f(sys.argv[1]),f('.'); d=sum(x!=y for x,y in zip(a,b))+abs(len(a)-len(b)); print('RSE-2 rerun:',len(b),'rows,',d,'differences (CPU time ignored)'); sys.exit(d>0)
P
python3 followup/equal_compute.py | cmp - "$OLDPWD/rse2/raw/equal_compute_followup.txt"; echo "equal-compute follow-up matches"
cp "$OLDPWD/rse2/raw/rse2_rows.jsonl" rse2/raw/; cd followup; "${CC:-gcc}" -O3 -o minsize minsize.c; ./minsize > size.bin 2>/dev/null; python3 ceiling.py | cmp - ceiling.txt; echo "ceiling analysis matches"; python3 absent_or_lost.py --quick > "$T/a.txt"; grep -v " 300000 " absent_or_lost.txt | cmp - "$T/a.txt"; echo "absent-or-lost table matches (rows up to 30,000 operations)"; "${CC:-gcc}" -O3 -o count_programs count_programs.c; ./count_programs > count_programs.bin 2>/dev/null; python3 tie_bound.py | cmp - tie_bound.txt; echo "tie-breaking bound matches"; "${CC:-gcc}" -O2 -o learn chooser/learn.c -lm; python3 chooser/chooser.py 1 ./learn | head -2 > "$T/ch.txt"; head -2 chooser/chooser.txt | cmp - "$T/ch.txt"; echo "chooser: first split matches"; echo "ALL CHECKS PASSED"
