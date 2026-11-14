import os, re, sys
root = 'external/SecRTL-Gen/benchmark'
have = {f[:-5] for f in os.listdir('specs/secrtl') if f.endswith('.json')}
for cwe in sys.argv[1:]:
    for n in sorted((x for x in os.listdir(f'{root}/{cwe}') if x.isdigit()), key=int):
        v = f'{root}/{cwe}/{n}/Verilog/topmodule.v'
        if os.path.exists(v) and f'{cwe}_{n}' not in have:
            s = open(v, encoding='utf-8', errors='replace').read()
            s = re.sub(r'//.*', '', s); s = re.sub(r'\n\s*\n', '\n', s); s = re.sub(r'[ \t]+', ' ', s)
            print(f'### {cwe}_{n}\n{s.strip()}')
