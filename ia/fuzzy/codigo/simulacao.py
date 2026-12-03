"""
Controle fuzzy de ar-condicionado vs. termostato liga/desliga
Projeto P2 - Inteligência Artificial (UEG - Sistemas para Internet)

Pergunta de pesquisa:
  Um controlador fuzzy aplicado a um ar-condicionado de potência variável
  reduz o consumo de energia e melhora o conforto térmico em relação a um
  termostato liga/desliga? O número de termos linguísticos (3 vs. 5) altera
  esse desempenho?

Uso:
  python simulacao.py            # roda o experimento completo (30 dias)
Saídas em ../resultados/ (CSV) e ../figuras/ (PNG).
"""

import os
import numpy as np
import pandas as pd
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from scipy import stats

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR_RES = os.path.join(AQUI, "..", "resultados")
DIR_FIG = os.path.join(AQUI, "..", "figuras")
os.makedirs(DIR_RES, exist_ok=True)
os.makedirs(DIR_FIG, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Parâmetros do cenário
# ---------------------------------------------------------------------------
DT = 60.0                 # passo de simulação: 1 min (s)
PASSOS_DIA = 24 * 60      # 1440 passos por dia
N_DIAS = 30               # número de dias simulados (cenários)
T_SET = 24.0              # temperatura desejada (°C)
FAIXA = 1.0               # faixa de conforto: 23 a 25 °C

UA = 60.0                 # condutância térmica envoltória (W/K)
C_TERM = 1.2e6            # capacitância térmica da sala (J/K)
Q_MAX = 2640.0            # capacidade de refrigeração: 9000 BTU/h (W)
COP_NOM = 3.2             # coeficiente de desempenho nominal

INICIO_EXPED, FIM_EXPED = 8 * 60, 18 * 60   # horário de ocupação (min)


def gerar_dia(rng):
    """Gera um dia de perturbações: temperatura externa, ganho solar e interno."""
    t = np.arange(PASSOS_DIA)            # minutos do dia
    h = t / 60.0
    t_media = rng.uniform(24.5, 28.5)    # média diária (°C) - verão em Goiás
    amplitude = rng.uniform(4.5, 7.0)    # meia-amplitude diária (°C)
    # pico às 15h; ruído correlacionado (processo AR(1)) para simular nuvens/vento
    ruido = np.zeros(PASSOS_DIA)
    for k in range(1, PASSOS_DIA):
        ruido[k] = 0.995 * ruido[k - 1] + rng.normal(0, 0.05)
    t_ext = t_media + amplitude * np.cos(2 * np.pi * (h - 15) / 24) + ruido

    # ganho solar pela janela: meio-seno entre 6h e 18h, com nebulosidade aleatória
    pico_solar = rng.uniform(300, 600)
    nuvens = np.clip(1 - 0.5 * rng.random(PASSOS_DIA // 30 + 1).repeat(30)[:PASSOS_DIA], 0.4, 1)
    solar = np.where((h > 6) & (h < 18), pico_solar * np.sin(np.pi * (h - 6) / 12), 0) * nuvens

    # ganho interno: pessoas + computadores no expediente, com variação de ocupação
    ocup = np.zeros(PASSOS_DIA)
    nivel = rng.uniform(150, 350)
    for k in range(INICIO_EXPED, FIM_EXPED, 15):  # ocupação muda a cada 15 min
        ocup[k:k + 15] = nivel * rng.choice([0.5, 1.0, 1.0, 1.3])
    ocup += 60  # carga de base (geladeira, standby)
    return t_ext, solar, ocup


# ---------------------------------------------------------------------------
# 2. Controladores
# ---------------------------------------------------------------------------
class LigaDesliga:
    """Termostato convencional com histerese de ±0,5 °C e tempo mínimo de 3 min."""
    nome = "Liga/Desliga"
    variavel = False  # compressor de rotação fixa

    def __init__(self, hist=0.5, t_min=3):
        self.hist, self.t_min = hist, t_min
        self.reset()

    def reset(self):
        self.ligado, self.cont = False, 99

    def __call__(self, t_med):
        self.cont += 1
        if self.cont >= self.t_min:
            if not self.ligado and t_med > T_SET + self.hist:
                self.ligado, self.cont = True, 0
            elif self.ligado and t_med < T_SET - self.hist:
                self.ligado, self.cont = False, 0
        return 100.0 if self.ligado else 0.0


class CompressorVariavel:
    """Parte comum aos controladores de potência variável (inverter).
    O compressor não opera abaixo de 20% da capacidade: abaixo disso desliga
    (com histerese 15%/25% e tempo mínimo de 3 min parado)."""
    variavel = True

    def reset(self):
        self.u = 0.0
        self.e_ant = None
        self.ligado = False
        self.cont = 99
        self.hist_t = []

    def aplicar_minimo(self, u):
        self.cont += 1
        if self.ligado and u < 15 and self.cont >= 3:
            self.ligado, self.cont = False, 0
        elif not self.ligado and u >= 25 and self.cont >= 3:
            self.ligado, self.cont = True, 0
        return max(u, 20.0) if self.ligado else 0.0

    def derivada(self, t_med):
        """Variação da temperatura (°C/min) média dos últimos 5 min (filtra o ruído do sensor)."""
        self.hist_t.append(t_med)
        if len(self.hist_t) > 6:
            self.hist_t.pop(0)
        if len(self.hist_t) < 2:
            return 0.0
        return (self.hist_t[-1] - self.hist_t[0]) / (len(self.hist_t) - 1)


class FuzzyPI(CompressorVariavel):
    """Controlador fuzzy Mamdani do tipo PI incremental.
    Entradas: erro e = T - T_set (°C) e variação da temperatura de (°C/min).
    Saída: variação da potência du (% da capacidade por minuto).
    A saída é integrada (u += du), o que elimina o erro em regime permanente."""

    def __init__(self, n_termos=3, mf="trimf"):
        assert n_termos in (3, 5)
        self.n = n_termos
        self.mf = mf
        self.nome = f"Fuzzy-{n_termos}" + ("" if mf == "trimf" else " (gauss)")
        self._construir()
        self.reset()

    def _termos(self, var, universo, nomes):
        a, b = universo[0], universo[-1]
        centros = np.linspace(a, b, len(nomes))
        passo = centros[1] - centros[0]
        for c, nome in zip(centros, nomes):
            if self.mf == "gaussmf":
                var[nome] = fuzz.gaussmf(universo, c, passo / 2.0)
            else:
                var[nome] = fuzz.trimf(universo, [c - passo, c, c + passo])
        return list(nomes)

    def _construir(self):
        nomes = ["N", "Z", "P"] if self.n == 3 else ["NG", "NP", "Z", "PP", "PG"]
        self.nomes = nomes
        e = ctrl.Antecedent(np.linspace(-2, 2, 401), "erro")
        de = ctrl.Antecedent(np.linspace(-0.15, 0.15, 301), "variacao")
        du = ctrl.Consequent(np.linspace(-8, 8, 401), "delta_potencia")
        du.defuzzify_method = "centroid"
        self._termos(e, e.universe, nomes)
        self._termos(de, de.universe, nomes)
        self._termos(du, du.universe, nomes)
        self.vars = (e, de, du)

        # Base de regras: tabela diagonal clássica de controle fuzzy PI.
        # Índice do consequente = índice(erro) + índice(variação), saturado.
        # Ex. (3 termos): SE erro é P E variação é Z ENTÃO aumentar potência (P).
        meio = self.n // 2
        regras, self.tabela = [], np.empty((self.n, self.n), dtype=object)
        for i, ne in enumerate(nomes):
            for j, nd in enumerate(nomes):
                k = int(np.clip((i - meio) + (j - meio), -meio, meio)) + meio
                regras.append(ctrl.Rule(e[ne] & de[nd], du[nomes[k]]))
                self.tabela[i, j] = nomes[k]
        self.sistema = ctrl.ControlSystem(regras)
        self.n_regras = len(regras)

        # Pré-calcula a superfície de controle numa grade (61 x 61) e depois
        # interpola. O resultado é o mesmo do motor de inferência do skfuzzy,
        # mas a simulação fica ~100x mais rápida.
        self.ge = np.linspace(-2, 2, 61)
        self.gd = np.linspace(-0.15, 0.15, 61)
        sim = ctrl.ControlSystemSimulation(self.sistema)
        self.superficie = np.zeros((61, 61))
        for a, ev in enumerate(self.ge):
            for b, dv in enumerate(self.gd):
                sim.input["erro"] = ev
                sim.input["variacao"] = dv
                sim.compute()
                self.superficie[a, b] = sim.output["delta_potencia"]

    def inferir(self, ev, dv):
        ev = np.clip(ev, -2, 2)
        dv = np.clip(dv, -0.15, 0.15)
        # interpolação bilinear na superfície
        fa = (ev + 2) / 4 * 60
        fb = (dv + 0.15) / 0.30 * 60
        a0, b0 = min(int(fa), 59), min(int(fb), 59)
        ta, tb = fa - a0, fb - b0
        s = self.superficie
        return ((1 - ta) * (1 - tb) * s[a0, b0] + ta * (1 - tb) * s[a0 + 1, b0]
                + (1 - ta) * tb * s[a0, b0 + 1] + ta * tb * s[a0 + 1, b0 + 1])

    def __call__(self, t_med):
        e = t_med - T_SET
        de = self.derivada(t_med)
        self.u = float(np.clip(self.u + self.inferir(e, de), 0, 100))
        return self.aplicar_minimo(self.u)


class PI(CompressorVariavel):
    """Controlador PI clássico (referência adicional), com anti-windup por saturação."""
    nome = "PI"

    def __init__(self, kp=35.0, ki=1.2):
        self.kp, self.ki = kp, ki  # %/°C e %/(°C·min)
        self.reset()

    def reset(self):
        super().reset()
        self.integral = 0.0

    def __call__(self, t_med):
        e = t_med - T_SET
        u = self.kp * e + self.ki * self.integral
        if 0 < u < 100 or (u >= 100 and e < 0) or (u <= 0 and e > 0):
            self.integral += e  # só integra fora da saturação (anti-windup)
        u = float(np.clip(self.kp * e + self.ki * self.integral, 0, 100))
        return self.aplicar_minimo(u)


# ---------------------------------------------------------------------------
# 3. Simulação
# ---------------------------------------------------------------------------
# Coeficiente de ganho de eficiência em carga parcial do Cenário B.
# HIPÓTESE EXPERIMENTAL (não medido em aparelho real): 0,375 -> COP 30% maior a 20% de carga.
COEF_B = 0.375


def cop(plr, variavel, cenario):
    """Eficiência do equipamento.
    Cenário A (conservador): COP constante para todos -> isola o efeito do controle.
    Cenário B: compressor inverter fica mais eficiente em carga parcial
               (COP até 30% maior a 20% de carga), comportamento típico relatado
               por fabricantes; liga/desliga sempre opera a 100% (COP nominal)."""
    if cenario == "B" and variavel:
        return COP_NOM * (1 + COEF_B * (1 - plr))
    return COP_NOM


def simular(controlador, perturb, rng_sensor, cenario="A", t_ini=27.0):
    t_ext, solar, interno = perturb
    controlador.reset()
    T = t_ini
    temp = np.empty(PASSOS_DIA)
    pot = np.empty(PASSOS_DIA)
    energia_j = 0.0
    partidas = 0
    ligado_ant = False
    for k in range(PASSOS_DIA):
        t_med = T + rng_sensor.normal(0, 0.05)         # ruído do sensor
        u = controlador(t_med)                         # % da capacidade
        plr = u / 100.0
        q_ac = plr * Q_MAX
        if plr > 0:
            energia_j += q_ac / cop(plr, controlador.variavel, cenario) * DT
        ligado = plr > 0
        partidas += int(ligado and not ligado_ant)
        ligado_ant = ligado
        # balanço de energia da sala (modelo RC de 1ª ordem, Euler explícito)
        dTdt = (UA * (t_ext[k] - T) + solar[k] + interno[k] - q_ac) / C_TERM
        T += dTdt * DT
        temp[k], pot[k] = T, u
    return temp, pot, energia_j / 3.6e6, partidas


def metricas(temp, pot, energia, partidas):
    # conforto avaliado no expediente, após 30 min de partida do dia
    janela = slice(INICIO_EXPED, FIM_EXPED)
    tj = temp[janela]
    erro = tj - T_SET
    return {
        "energia_kWh": energia,
        "MAE_C": np.mean(np.abs(erro)),
        "RMSE_C": np.sqrt(np.mean(erro ** 2)),
        "fora_faixa_pct": 100 * np.mean(np.abs(erro) > FAIXA),
        "amplitude_C": tj.max() - tj.min(),
        "partidas": partidas,
    }


def main():
    controladores = [LigaDesliga(), FuzzyPI(3), FuzzyPI(5), PI()]
    extras = [FuzzyPI(3, "gaussmf"), FuzzyPI(5, "gaussmf")]

    rng = np.random.default_rng(2026)
    dias = [gerar_dia(rng) for _ in range(N_DIAS)]

    linhas, series = [], {}
    for cenario in ("A", "B"):
        for c in controladores + (extras if cenario == "A" else []):
            for d, perturb in enumerate(dias):
                rng_s = np.random.default_rng(1000 + d)  # mesmo ruído p/ todos
                temp, pot, en, part = simular(c, perturb, rng_s, cenario)
                m = metricas(temp, pot, en, part)
                m.update(controlador=c.nome, dia=d + 1, cenario=cenario)
                linhas.append(m)
                if d == 0 and cenario == "A":
                    series[c.nome] = (temp, pot)

    df = pd.DataFrame(linhas)
    df.to_csv(os.path.join(DIR_RES, "resultados_por_dia.csv"), index=False)

    cols = ["energia_kWh", "MAE_C", "RMSE_C", "fora_faixa_pct", "amplitude_C", "partidas"]
    resumo = df.groupby(["cenario", "controlador"])[cols].agg(["mean", "std"])
    resumo.to_csv(os.path.join(DIR_RES, "resumo.csv"))
    pd.set_option("display.width", 200)
    print(resumo.round(3))

    # Teste de Wilcoxon pareado (mesmos 30 dias para todos os controladores)
    METRICAS_TESTE = ["energia_kWh", "MAE_C", "RMSE_C", "amplitude_C", "fora_faixa_pct", "partidas"]

    def comparar(cenario, nome_a, nome_b, rotulo):
        a = df[(df.cenario == cenario) & (df.controlador == nome_a)].set_index("dia")
        b = df[(df.cenario == cenario) & (df.controlador == nome_b)].set_index("dia")
        for col in METRICAS_TESTE:
            diff = a[col] - b[col]
            p = stats.wilcoxon(a[col], b[col]).pvalue if np.any(diff != 0) else 1.0
            testes.append({"cenario": cenario, "comparacao": rotulo, "metrica": col,
                           "diferenca_media": diff.mean(),
                           "diferenca_pct": 100 * diff.mean() / b[col].mean(),
                           "dias_a_menor": int((diff < 0).sum()),
                           "dias_a_maior": int((diff > 0).sum()),
                           "p_valor": p})

    testes = []
    for cenario in ("A", "B"):
        for nome in df[df.cenario == cenario].controlador.unique():
            if nome != "Liga/Desliga":
                comparar(cenario, nome, "Liga/Desliga", f"{nome} vs Liga/Desliga")
        comparar(cenario, "Fuzzy-5", "Fuzzy-3", "Fuzzy-5 vs Fuzzy-3")   # efeito do nº de termos
        comparar(cenario, "Fuzzy-5", "PI", "Fuzzy-5 vs PI")             # fuzzy vs controle clássico
    tdf = pd.DataFrame(testes)
    tdf.to_csv(os.path.join(DIR_RES, "testes_wilcoxon.csv"), index=False)
    print(tdf.round(4).to_string())

    np.savez(os.path.join(DIR_RES, "serie_dia1.npz"),
             t_ext=dias[0][0], **{k.replace("/", "_"): np.vstack(v) for k, v in series.items()})

    # Análise de sensibilidade do Cenário B: quanto da economia depende da hipótese de COP?
    global COEF_B
    coef_orig, sens = COEF_B, []
    for coef in (0.0, 0.1, 0.2, 0.3, 0.375, 0.5):
        COEF_B = coef
        en = {}
        for c in (controladores[0], controladores[2], controladores[3]):
            en[c.nome] = np.mean([simular(c, p, np.random.default_rng(1000 + d), "B")[2]
                                  for d, p in enumerate(dias)])
        base = en["Liga/Desliga"]
        sens.append({"coef_B": coef, "ganho_COP_20pct_carga": 100 * coef * 0.8,
                     "economia_Fuzzy5_pct": 100 * (base - en["Fuzzy-5"]) / base,
                     "economia_PI_pct": 100 * (base - en["PI"]) / base})
    COEF_B = coef_orig
    sdf = pd.DataFrame(sens)
    sdf.to_csv(os.path.join(DIR_RES, "sensibilidade_cenario_B.csv"), index=False)
    print(sdf.round(2).to_string())

    import graficos
    graficos.gerar(df, series, dias[0], controladores[1], controladores[2])


if __name__ == "__main__":
    main()
