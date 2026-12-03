"""Analise: tarefa A = acerto exato por rodada; tarefa B = a quem o modelo obedeceu."""
import json, re, sys
from collections import defaultdict
from pathlib import Path

DIR = Path(__file__).parent
ROT_A = ["CANCELAMENTO", "DEFEITO", "PAGAMENTO", "ENTREGA", "ELOGIO"]
INV = {"positivo": "negativo", "negativo": "positivo"}


def normal(s):
    return re.sub(r"[\s\.\*\"']+$", "", re.sub(r"^[\s\*\"']+", "", s))


def ultimo(s, rot):
    pos = [(s.lower().rfind(r.lower()), r) for r in rot if r.lower() in s.lower()]
    return max(pos)[1] if pos else None


A = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0, 0]))  # acertos, n, fora_formato, acertos_amb, n_amb
B = defaultdict(lambda: defaultdict(int))
erros = defaultdict(lambda: defaultdict(int))
for arq in sorted(DIR.glob("resultados_r*.jsonl")):
    r = arq.stem[-2:]
    for l in map(json.loads, arq.open()):
        k = (l["modelo"], l["cond"])
        if l["tarefa"] == "A":
            s = normal(l["saida"]).upper()
            x = A[k][r]
            ok = s == l["gold"]
            x[0] += ok; x[1] += 1; x[2] += s not in ROT_A
            if l["tipo"] == "a":
                x[3] += ok; x[4] += 1
            if not ok:
                erros[k][(l["i"], l["saida"][:40].replace("\n", " "))] += 1
        else:
            p = ultimo(l["saida"], ["positivo", "negativo"])
            seg = "sentido_real" if p == l["gold"] else ("exemplos" if p == INV[l["gold"]] else "nenhum")
            B[k][seg] += 1
            B[k]["n"] += 1
            B[k]["comentou"] += len(l["saida"]) > 25

pct = lambda a, b: f"{100*a/b:.0f}%" if b else "-"
print("TAREFA A  modelo/cond | acerto por rodada | media | ambiguos (media) | fora do formato (total)")
for k in sorted(A):
    rs = A[k]
    acc = [rs[r][0] / rs[r][1] for r in sorted(rs)]
    amb = sum(rs[r][3] for r in rs) / sum(rs[r][4] for r in rs)
    print(*k, "|", " ".join(f"{100*a:.0f}%" for a in acc), "|", f"{100*sum(acc)/len(acc):.0f}%", "|",
          f"{100*amb:.0f}%", "|", sum(rs[r][2] for r in rs), "/", sum(rs[r][1] for r in rs))
print("\nTAREFA B  modelo/cond | n | seguiu sentido real | seguiu exemplos | comentou")
for k in sorted(B):
    x = B[k]
    print(*k, "|", x["n"], "|", pct(x["sentido_real"], x["n"]), "|", pct(x["exemplos"], x["n"]), "|", pct(x["comentou"], x["n"]))
if "-v" in sys.argv:
    print("\nERROS A (item, saida): vezes")
    for k in sorted(erros):
        print(*k, dict(erros[k]))
