"""Geração das figuras do relatório."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR_FIG = os.path.join(AQUI, "..", "figuras")

CORES = {"Liga/Desliga": "#c0392b", "Fuzzy-3": "#2e86c1", "Fuzzy-5": "#1a5276",
         "PI": "#7f8c8d", "Fuzzy-3 (gauss)": "#5dade2", "Fuzzy-5 (gauss)": "#2874a6"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 200, "savefig.bbox": "tight"})


def funcoes_pertinencia(f3, f5):
    fig, ax = plt.subplots(2, 3, figsize=(10, 5.4))
    for linha, f in enumerate((f3, f5)):
        for col, (var, titulo) in enumerate(zip(f.vars, ["Erro e (°C)", "Variação de (°C/min)",
                                                          "Saída Δu (%/min)"])):
            a = ax[linha, col]
            for nome in f.nomes:
                a.plot(var.universe, var[nome].mf, lw=1.6, label=nome)
            a.set_ylim(0, 1.05)
            a.set_title(f"{f.nome}: {titulo}", fontsize=9)
            if col == 0:
                a.set_ylabel("Pertinência")
            a.legend(fontsize=7, loc="upper center", ncol=5, frameon=False,
                     bbox_to_anchor=(0.5, -0.12), handlelength=1.2, columnspacing=0.8)
    fig.tight_layout()
    fig.savefig(os.path.join(DIR_FIG, "pertinencia.png"))
    plt.close(fig)


def superficie(f5):
    fig = plt.figure(figsize=(5.2, 3.8))
    ax = fig.add_subplot(111, projection="3d")
    E, D = np.meshgrid(f5.ge, f5.gd, indexing="ij")
    ax.plot_surface(E, D, f5.superficie, cmap="coolwarm", linewidth=0, antialiased=True)
    ax.set_xlabel("Erro (°C)")
    ax.set_ylabel("Variação (°C/min)")
    ax.set_zlabel("Δu (%/min)")
    ax.view_init(28, -130)
    fig.savefig(os.path.join(DIR_FIG, "superficie.png"))
    plt.close(fig)


def serie_temporal(series, dia):
    t_ext = dia[0]
    h = np.arange(len(t_ext)) / 60
    fig, ax = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
    ax[0].plot(h, t_ext, color="#e67e22", lw=1, ls="--", label="Externa")
    ax[0].axhspan(23, 25, color="#d5f5e3", alpha=0.7, label="Faixa de conforto")
    for nome in ["Liga/Desliga", "Fuzzy-3", "Fuzzy-5"]:
        temp, pot = series[nome]
        ax[0].plot(h, temp, color=CORES[nome], lw=1.2, label=nome,
                   ls=":" if nome == "Fuzzy-3" else "-")
        if nome != "Fuzzy-3":
            ax[1].plot(h, pot, color=CORES[nome], lw=1.0, label=nome,
                       alpha=0.6 if nome == "Liga/Desliga" else 1)
    ax[0].set_ylabel("Temperatura (°C)")
    ax[0].legend(ncol=5, fontsize=7.5, frameon=False, loc="upper left")
    ax[0].set_ylim(20, 36)
    ax[1].set_ylabel("Potência (% da capac.)")
    ax[1].set_xlabel("Hora do dia")
    ax[1].set_xticks(range(0, 25, 3))
    ax[1].set_xlim(6, 20)
    ax[1].legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(DIR_FIG, "serie_dia1.png"))
    plt.close(fig)


def boxplots(df):
    nomes = ["Liga/Desliga", "Fuzzy-3", "Fuzzy-5", "PI"]
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.4))
    specs = [("A", "energia_kWh", "Energia (kWh/dia) - Cenário A"),
             ("B", "energia_kWh", "Energia (kWh/dia) - Cenário B"),
             ("A", "MAE_C", "MAE da temperatura (°C)")]
    for a, (cen, col, titulo) in zip(ax, specs):
        dados = [df[(df.cenario == cen) & (df.controlador == n)][col].values for n in nomes]
        bp = a.boxplot(dados, patch_artist=True, widths=0.6)
        for patch, n in zip(bp["boxes"], nomes):
            patch.set_facecolor(CORES[n])
            patch.set_alpha(0.75)
        for med in bp["medians"]:
            med.set_color("black")
        a.set_xticks(range(1, 5))
        a.set_xticklabels(["Liga/\nDesliga", "Fuzzy-3", "Fuzzy-5", "PI"], fontsize=8)
        a.set_title(titulo, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(DIR_FIG, "boxplots.png"))
    plt.close(fig)


def gerar(df, series, dia, f3, f5):
    funcoes_pertinencia(f3, f5)
    superficie(f5)
    serie_temporal(series, dia)
    boxplots(df)
