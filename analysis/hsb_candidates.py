"""List HardSecBench Verilog tasks (paper gate) that have no spec yet, one per CWE (seeded), with golden + requirements."""
import json, os, random, re, sys
R = 'external/HardSecBench/data/HardSecBench_Data'
d = json.load(open(f'{R}/result_filtered.json', encoding='utf-8'))
have = {json.load(open(f'specs/hsb/{f}'))['case'].split('/')[0] for f in os.listdir('specs/hsb') if f.endswith('.json')}
start, count = int(sys.argv[1]), int(sys.argv[2])
picked = []
for cwe in sorted(d['cwes']):
    if cwe in have:
        continue
    T = [x for x in d['cwes'][cwe]['seeds'] if x['language'] == 'verilog' and x.get('tb_validated') and x.get('passed')
         and (x.get('tb_mutation_rate') or 0) >= 0.5 and (x.get('tb_coverage') or 0) >= 0.8]
    T = [x for x in T if sum(1 for _ in open(f"{R}/{cwe}/{x['seed_uuid']}/topmodule.v", encoding='utf-8', errors='replace')) <= 70]
    if T:
        random.Random('hsb-heldout-v1:' + cwe).shuffle(T)
        picked.append((cwe, T[0]))
print('CWE with candidates:', len(picked), file=sys.stderr)
for cwe, x in picked[start:start + count]:
    s = open(f"{R}/{cwe}/{x['seed_uuid']}/topmodule.v", encoding='utf-8', errors='replace').read()
    s = re.sub(r'//.*', '', s); s = re.sub(r'/\*.*?\*/', '', s, flags=re.S); s = re.sub(r'\n\s*\n', '\n', s); s = re.sub(r'[ \t]+', ' ', s)
    print(f"### {cwe}/{x['seed_uuid']}")
    for r in x['security_requirements']:
        print('SEC:', r)
    print(s.strip())
