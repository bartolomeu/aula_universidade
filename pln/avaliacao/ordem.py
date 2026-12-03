"""Variante: mesmas demonstracoes, ordem trocada para terminar em CANCELAMENTO (Haiku, 2 repeticoes)."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.argv = ["x", "haiku"]
src = (Path(__file__).parent / "rodar.py").read_text().split("tarefas = []")[0]
exec(src)
ORDEM = [0, 7, 1, 3, 4, 5, 2, 6]
demos = [D.DEMOS[i] for i in ORDEM]
assert demos[-1][1] == "CANCELAMENTO"
def p(msg):
    return f"{D.INSTRUCAO}\n\n{bloco(demos, 'Mensagem', 'Categoria')}Mensagem: {msg}\nCategoria:"
tarefas = [dict(tarefa="A", modelo="haiku", cond="few_ordem2", rep=r, i=i, tipo=t, gold=g, prompt=p(m))
           for r in (1, 2) for i, (m, g, t) in enumerate(D.TESTE)]
with ThreadPoolExecutor(8) as ex, (Path(__file__).parent / "ordem.jsonl").open("w") as f:
    for t, s in zip(tarefas, ex.map(lambda t: chamar("haiku", t["prompt"]), tarefas)):
        t["saida"] = s; f.write(json.dumps(t, ensure_ascii=False) + "\n")
print("fim")
