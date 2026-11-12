"""Add a STRATEGIES env option to the main generate call of labpc/lab.sh (writes LF line endings)."""
p = "labpc/lab.sh"
s = open(p, newline="").read().replace("\r\n", "\n")
old = '''  python -m secpipe generate --out "results/gen_${slug}.jsonl" --samples "$samples" --rounds "$rounds" \\
      --workers "${WORKERS:-12}"'''
new = '''  python -m secpipe generate --out "results/gen_${slug}.jsonl" --samples "$samples" --rounds "$rounds" \\
      --strategies "${STRATEGIES:-vanilla,cwe_hint,obligation_hint,tb_feedback,cex_feedback}" \\
      --workers "${WORKERS:-12}"'''
assert old in s, "pattern not found"
s = s.replace(old, new)
open(p, "w", newline="\n").write(s)
print("patched")
