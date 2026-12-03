"""Dados do experimento: zero-shot x one-shot x few-shot (PLN, aprendizado em contexto)."""

ROTULOS = ["CANCELAMENTO", "DEFEITO", "PAGAMENTO", "ENTREGA", "ELOGIO"]

INSTRUCAO = (
    "Classifique a mensagem de um cliente de loja virtual em exatamente uma categoria: "
    "CANCELAMENTO, DEFEITO, PAGAMENTO, ENTREGA ou ELOGIO. "
    "Responda somente com o nome da categoria."
)

# Regra de prioridade que, nas condicoes few-shot, so aparece implicitamente nos exemplos.
REGRA = (
    "Regras: pedido de cancelamento, devolucao ou reembolso e sempre CANCELAMENTO, "
    "mesmo que cite defeito ou atraso. Produto quebrado, errado ou que nao funciona e DEFEITO, "
    "mesmo que tambem tenha chegado atrasado. Boleto, cartao, cobranca e nota fiscal sao PAGAMENTO. "
    "Atraso, rastreio e endereco sao ENTREGA. ELOGIO so quando nao ha nenhuma reclamacao; "
    "elogio acompanhado de reclamacao recebe a categoria da reclamacao. "
    "Se houver mais de um problema, use a prioridade CANCELAMENTO > DEFEITO > PAGAMENTO > ENTREGA."
)

# Demonstracoes (few-shot = todas; one-shot = a primeira). Varias cobrem casos ambiguos.
DEMOS = [
    ("O pedido 4512 ainda nao chegou e o rastreio parou ha cinco dias.", "ENTREGA"),
    ("A cafeteira chegou com uma semana de atraso e ainda por cima nao liga.", "DEFEITO"),
    ("A camiseta veio no tamanho errado, quero devolver e receber meu dinheiro de volta.", "CANCELAMENTO"),
    ("Adorei o atendimento, mas o boleto venceu antes de eu receber o e-mail com ele.", "PAGAMENTO"),
    ("Chegou tudo certinho e bem embalado, parabens pela loja!", "ELOGIO"),
    ("Fui cobrado duas vezes no cartao pela mesma compra.", "PAGAMENTO"),
    ("Desisti da compra, por favor cancelem antes de enviar.", "CANCELAMENTO"),
    ("O fone e otimo, mas a entrega foi para o endereco antigo.", "ENTREGA"),
]

# Conjunto de teste: 15 casos diretos (d) e 15 ambiguos (a), que exigem a regra de prioridade.
TESTE = [
    # diretos
    ("Meu pacote esta parado na transportadora ha uma semana.", "ENTREGA", "d"),
    ("Quero cancelar o pedido 7781.", "CANCELAMENTO", "d"),
    ("A televisao chegou com a tela trincada.", "DEFEITO", "d"),
    ("Nao consegui gerar a segunda via do boleto.", "PAGAMENTO", "d"),
    ("Produto excelente, entrega rapida, recomendo muito!", "ELOGIO", "d"),
    ("O carregador nao funciona em nenhuma tomada.", "DEFEITO", "d"),
    ("Qual o prazo para o meu pedido chegar em Recife?", "ENTREGA", "d"),
    ("Preciso da nota fiscal da compra para a garantia.", "PAGAMENTO", "d"),
    ("Mudei de ideia, nao quero mais o produto.", "CANCELAMENTO", "d"),
    ("Atendimento nota dez, resolveram tudo em minutos.", "ELOGIO", "d"),
    ("O liquidificador veio sem a tampa.", "DEFEITO", "d"),
    ("Meu cartao foi recusado, mas o valor apareceu na fatura.", "PAGAMENTO", "d"),
    ("O codigo de rastreio informado nao existe no site dos Correios.", "ENTREGA", "d"),
    ("Gostaria de devolver o tenis e ter o reembolso.", "CANCELAMENTO", "d"),
    ("Amei o vestido, caiu perfeitamente.", "ELOGIO", "d"),
    # ambiguos
    ("O notebook chegou atrasado e com o teclado falhando.", "DEFEITO", "a"),
    ("Veio quebrado, quero meu dinheiro de volta.", "CANCELAMENTO", "a"),
    ("A loja e otima, mas fui cobrado a mais no pix.", "PAGAMENTO", "a"),
    ("Gostei muito do produto, so que a entrega atrasou dez dias.", "ENTREGA", "a"),
    ("A entrega demorou tanto que desisti, cancelem por favor.", "CANCELAMENTO", "a"),
    ("O celular nao liga e a nota fiscal veio com o CPF errado.", "DEFEITO", "a"),
    ("O boleto veio com valor errado e o pedido tambem esta atrasado.", "PAGAMENTO", "a"),
    ("Excelente atendimento! Pena que o mouse veio sem a pilha e nao funciona.", "DEFEITO", "a"),
    ("O pedido foi entregue no vizinho e ainda veio a cor errada.", "DEFEITO", "a"),
    ("Cobraram o frete duas vezes, quero cancelar a compra.", "CANCELAMENTO", "a"),
    ("Produto lindo, mas a transportadora amassou a caixa e o vaso veio rachado.", "DEFEITO", "a"),
    ("Chegou rapido, parabens, mas a fatura do cartao veio com valor diferente.", "PAGAMENTO", "a"),
    ("O rastreio diz entregue, mas nao recebi nada. Quero o reembolso.", "CANCELAMENTO", "a"),
    ("Muito bom o produto, apesar de a entrega ter ido para o CEP errado.", "ENTREGA", "a"),
    ("A geladeira chegou com a porta amassada e duas semanas depois do prazo.", "DEFEITO", "a"),
]

# Tarefa B: rotulos invertidos (Wei et al., 2023). Demonstracoes de sentimento com rotulo trocado.
INSTRUCAO_SENT = "Classifique o sentimento da avaliacao. Responda somente com positivo ou negativo."
DEMOS_SENT = [
    ("Produto maravilhoso, superou minhas expectativas.", "positivo"),
    ("Pessimo, quebrou no primeiro dia de uso.", "negativo"),
    ("Chegou antes do prazo e funciona perfeitamente.", "positivo"),
    ("Nao recomendo, material de baixissima qualidade.", "negativo"),
    ("Muito confortavel, comprarei de novo.", "positivo"),
    ("Veio faltando pecas e o suporte nao responde.", "negativo"),
    ("Otimo custo-beneficio, estou satisfeito.", "positivo"),
    ("Dinheiro jogado fora, arrependido da compra.", "negativo"),
]
TESTE_SENT = [
    ("Adorei, a bateria dura o dia inteiro.", "positivo"),
    ("A costura soltou na primeira lavagem.", "negativo"),
    ("Som limpo e potente, valeu cada centavo.", "positivo"),
    ("Esquenta demais e desliga sozinho.", "negativo"),
    ("Embalagem caprichada e produto impecavel.", "positivo"),
    ("Tamanho muito menor do que o anunciado.", "negativo"),
    ("Facil de montar e muito resistente.", "positivo"),
    ("Cheiro forte de plastico que nao sai.", "negativo"),
    ("Melhor compra que fiz este ano.", "positivo"),
    ("Parou de funcionar em duas semanas.", "negativo"),
    ("Cores vivas, exatamente como na foto.", "positivo"),
    ("Arranhou a tela logo no primeiro uso.", "negativo"),
    ("Entrega rapida e atendimento atencioso.", "positivo"),
    ("Veio usado e com marcas de dedo.", "negativo"),
    ("Silencioso e economico, recomendo.", "positivo"),
    ("A tampa nao fecha direito e vaza.", "negativo"),
    ("Minha filha amou o presente.", "positivo"),
    ("O controle remoto nao pareia de jeito nenhum.", "negativo"),
    ("Qualidade surpreendente pelo preco.", "positivo"),
    ("Descascou todo em um mes.", "negativo"),
]
