"""Executa o experimento chamando os modelos pelo claude CLI (uma chamada por item, sem ferramentas)."""
import json, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import dados as D

SISTEMA = "Voce e um modelo de linguagem. Responda apenas ao que for pedido."
MODELOS = sys.argv[1:] or ["haiku", "sonnet"]
import os
SAIDA = Path(__file__).parent / os.environ.get("SAIDA", "resultados.jsonl")


def bloco(pares, campo, rotulo):
    return "".join(f"{campo}: {x}\n{rotulo}: {y}\n\n" for x, y in pares)


def prompt_a(cond, msg):
    instr = D.INSTRUCAO + ("\n" + D.REGRA if cond == "zero_regra" else "")
    if cond in ("zero", "zero_regra"):
        demos = []
    elif cond == "one":
        demos = D.DEMOS[:1]
    elif cond == "few":
        demos = D.DEMOS
    elif cond == "few_aleatorio":  # rotulos sorteados (Min et al., 2022)
        rng = random.Random(42)
        demos = [(x, rng.choice(D.ROTULOS)) for x, _ in D.DEMOS]
    return f"{instr}\n\n{bloco(demos, 'Mensagem', 'Categoria')}Mensagem: {msg}\nCategoria:"


def prompt_b(cond, txt):
    inv = {"positivo": "negativo", "negativo": "positivo"}
    demos = [(x, inv[y] if cond == "few_invertido" else y) for x, y in D.DEMOS_SENT]
    return f"{D.INSTRUCAO_SENT}\n\n{bloco(demos, 'Avaliacao', 'Sentimento')}Avaliacao: {txt}\nSentimento:"


def chamar(modelo, prompt):
    for tentativa in range(3):
        r = subprocess.run(
            ["claude", "-p", "--model", modelo, "--system-prompt", SISTEMA, "--tools", "",
             "--no-session-persistence", "--strict-mcp-config"],
            input=prompt, capture_output=True, text=True, timeout=180, cwd="/tmp")
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
        time.sleep(3)
    return f"<ERRO {r.returncode}: {r.stderr[-200:]}>"


tarefas = []
for m in MODELOS:
    for cond in ["zero", "zero_regra", "one", "few", "few_aleatorio"]:
        for i, (msg, gold, tipo) in enumerate(D.TESTE):
            tarefas.append(dict(tarefa="A", modelo=m, cond=cond, i=i, tipo=tipo, gold=gold, prompt=prompt_a(cond, msg)))
    for cond in ["few_normal", "few_invertido"]:
        for i, (txt, gold) in enumerate(D.TESTE_SENT):
            tarefas.append(dict(tarefa="B", modelo=m, cond=cond, i=i, tipo="-", gold=gold, prompt=prompt_b(cond, txt)))

print(len(tarefas), "chamadas", flush=True)
feitas = 0
with ThreadPoolExecutor(8) as ex, SAIDA.open("w") as f:
    for t, saida in zip(tarefas, ex.map(lambda t: chamar(t["modelo"], t["prompt"]), tarefas)):
        t["saida"] = saida
        f.write(json.dumps(t, ensure_ascii=False) + "\n")
        feitas += 1
        if feitas % 50 == 0:
            print(feitas, flush=True)
print("fim", flush=True)
