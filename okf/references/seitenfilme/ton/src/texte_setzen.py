"""Sprechtexte in film/<film>/saetze.json ersetzen (Fassung, die im Film tatsächlich gesprochen wird). Aufruf: python3 texte_setzen.py <film> <nr> <text> [<nr> <text> …]"""
import sys, json
f = f"/home/claude/jb/ton/film/{sys.argv[1]}/saetze.json"; P = json.load(open(f)); a = sys.argv[2:]
for k in range(0, len(a), 2): print(f"#{a[k]}: «{P['texte'][int(a[k])][:60]}» → «{a[k + 1][:60]}»"); P["texte"][int(a[k])] = a[k + 1]
json.dump(P, open(f, "w"), ensure_ascii=False, indent=1)
