# Controle Fuzzy de Ar-Condicionado vs. Termostato Liga/Desliga

Projeto P2 de Inteligência Artificial (UEG, Sistemas para Internet).

## Estrutura
- `codigo/simulacao.py`: modelo térmico da sala, os controladores (Liga/Desliga, Fuzzy-3, Fuzzy-5, PI), o experimento de 30 dias e o teste de Wilcoxon
- `codigo/graficos.py`: gera as figuras
- `resultados/`: métricas por dia, resumo (média ± desvio), testes de Wilcoxon (inclusive Fuzzy-5 vs PI) e a análise de sensibilidade do Cenário B (CSV)
- `figuras/`: gráficos gerados
- `relatorio/`: artigo no template SBC (`main.tex`, `referencias.bib`, `sbc-template.sty`, `sbc.bst`, `figuras/`) e o PDF compilado

## Como rodar
```bash
pip install -r requirements.txt
cd codigo
python simulacao.py      # leva ~1 min
```
Os dados são simulados e geram sempre os mesmos resultados (semente fixa 2026).

## Compilar o relatório
No Overleaf: envie a pasta `relatorio/` inteira e compile `main.tex` (pdfLaTeX + BibTeX).
Localmente: `pdflatex main && bibtex main && pdflatex main && pdflatex main`.

## Proposta inicial (para entregar antes)
1. **Integrantes:** (preencher)
2. **Título provisório:** Controle Fuzzy de Ar-Condicionado: Consumo de Energia e Conforto Térmico em Comparação a um Termostato Liga/Desliga
3. **Problema:** o termostato liga/desliga provoca oscilação de temperatura e muitas partidas do compressor; a lógica fuzzy é apontada como alternativa mais econômica.
4. **Pergunta:** um controlador fuzzy para um ar-condicionado de potência variável reduz o consumo de energia e melhora o conforto em relação a um termostato liga/desliga? O número de termos linguísticos (3 vs. 5) altera esse desempenho?
5. **Hipótese:** o fuzzy reduz o consumo em pelo menos 10% e estabiliza a temperatura; 5 termos é melhor que 3.
6. **Técnica:** Sistema Fuzzy Mamdani (PI incremental), com scikit-fuzzy.
7. **Cenário:** simulação de uma sala de escritório em 30 dias de verão em Goiás (modelo térmico RC).
8. **Métricas:** energia (kWh/dia), MAE da temperatura, % do tempo fora da faixa de conforto, amplitude, nº de partidas do compressor, teste de Wilcoxon pareado.
9. **Referência:** Kolokotsa et al. (2001), Energy and Buildings 33(6):531–543.
