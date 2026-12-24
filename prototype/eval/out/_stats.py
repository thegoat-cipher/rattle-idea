import hashlib, json, pathlib, collections
root = pathlib.Path('.').resolve()
for rel in ['eval/run_eval.py','eval/make_manifest.py','eval/README.md','eval/preregistration.tsv','eval/preregistration_positive.tsv','eval/artifacts/toy_check_753.txt','out/results.json','out/run_eval.log','out/manifest.json','out/manifest.yaml']:
    p = root / rel
    print(rel, p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()[:16])
d = json.load(open('out/results.json', encoding='utf-8'))
c = collections.Counter((r['experiment'], r['status']) for r in d['rows'])
for e in ["E1'", "E2'", "E3'", "E4'", "E5'", "E6'", "E7'", "E7'/E11'", "E8'", "E9'", "E10'", "E11'", "E12'"]:
    print(e, 'pass', c.get((e, 'pass'), 0), 'fail', c.get((e, 'fail'), 0), 'blocked', c.get((e, 'blocked'), 0))
print('blocked ids:', ','.join(r['id'] for r in d['rows'] if r['status'] == 'blocked'))
print('pass ids:', ','.join(r['id'] for r in d['rows'] if r['status'] == 'pass'))
