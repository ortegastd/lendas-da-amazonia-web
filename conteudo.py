"""As quatro narrativas e as doze questões do relatório da NAP 2."""

FASES = [
    {
        "nome": "Curupira",
        "titulo": "As pegadas na trilha",
        "cenario": "floresta",
        "personagem": "curupira",
        "historia": (
            "Ao entrar na mata, um caçador viu pegadas na lama. Seguiu as marcas até uma clareira, mas voltou ao ponto "
            "de partida. Atrás de uma árvore, um menino de cabelos vermelhos observava tudo. Era o Curupira, guardião da "
            "floresta e dos animais. Com os pés virados para trás, ele deixava rastros que confundiam quem ameaçava a mata."
        ),
        "perguntas": [
            ("O que o Curupira protege?", ("As cidades.", "A floresta e os animais.", "As estradas."), 1,
             "O Curupira é o guardião da floresta e dos animais."),
            ("Qual característica explica a direção das pegadas?", ("Os pés virados para trás.", "As asas.", "A cauda de peixe."), 0,
             "Seus pés virados para trás deixam rastros que parecem seguir na direção contrária."),
            ("Por que o Curupira deixou rastros na trilha?", ("Para indicar a saída.", "Para marcar a clareira.", "Para confundir o caçador."), 2,
             "Os rastros confundem quem ameaça a mata, ajudando a proteger a floresta."),
        ],
    },
    {
        "nome": "Iara",
        "titulo": "O canto do rio",
        "cenario": "rio",
        "personagem": "iara",
        "historia": (
            "No fim da tarde, uma canoa passou perto de um banco de areia. De repente, uma voz cantou tão bonito que "
            "o canoeiro parou de remar. Entre as ondas, ele viu uma sereia com cauda de peixe. Lembrou-se das histórias "
            "de sua avó sobre Iara, a Mãe d’Água, que vive nos rios amazônicos e encanta as pessoas com seu canto."
        ),
        "perguntas": [
            ("Onde vive a Iara?", ("Nas montanhas.", "Nas cavernas.", "Nos rios."), 2,
             "Iara vive nos rios amazônicos, como conta a avó do canoeiro."),
            ("O que fez o canoeiro parar de remar?", ("O canto da Iara.", "Uma dança na margem.", "Uma luz na mata."), 0,
             "O canoeiro ouviu o canto da Iara e, encantado, parou de remar."),
            ("Que outro nome a avó do canoeiro usava para falar da Iara?", ("Mãe da Floresta.", "Mãe d’Água.", "Rainha do Sol."), 1,
             "Na versão apresentada, Iara também é conhecida como Mãe d’Água."),
        ],
    },
    {
        "nome": "Boto-cor-de-rosa",
        "titulo": "O visitante da festa",
        "cenario": "festa",
        "personagem": "boto",
        "historia": (
            "Naquela noite, um rapaz vestido de branco chegou à festa da comunidade. Dançou a noite inteira sem tirar "
            "o chapéu. Quando o dia clareou, voltou para a beira do rio e sumiu na água. Os moradores contavam que era "
            "o Boto-cor-de-rosa. Segundo a lenda, ele se transforma em homem e usa o chapéu para esconder o orifício por "
            "onde respira no alto da cabeça."
        ),
        "perguntas": [
            ("Que forma o Boto assume para ir à festa?", ("A de um pássaro.", "A de um homem.", "A de uma onça."), 1,
             "Nessa versão da lenda, o Boto se transforma em um homem e vai à festa."),
            ("Que acessório esconde a pista sobre a identidade do visitante?", ("Um chapéu.", "Um colar.", "Um par de óculos."), 0,
             "O chapéu esconde o orifício por onde o Boto respira no alto da cabeça."),
            ("De que cor eram as roupas do rapaz?", ("Verdes.", "Vermelhas.", "Brancas."), 2,
             "O rapaz chegou à festa vestido de branco, uma pista da sua identidade."),
        ],
    },
    {
        "nome": "Matinta Perera",
        "titulo": "O assobio no telhado",
        "cenario": "casa",
        "personagem": "matinta",
        "historia": (
            "A casa já estava em silêncio quando um assobio longo e agudo atravessou o quintal. Na janela, uma menina "
            "viu a sombra de uma ave no telhado. Pela manhã, sua avó contou que, em uma das versões da lenda, a "
            "Matinta Perera é uma senhora que se transforma em pássaro durante a noite. Em outras histórias, a ave "
            "acompanha a senhora em suas andanças."
        ),
        "perguntas": [
            ("Que som chamou a atenção da menina?", ("Um rugido.", "Uma cantiga.", "Um assobio."), 2,
             "Um assobio longo e agudo atravessou o quintal e chamou a atenção da menina."),
            ("Em que período a Matinta costuma aparecer nessa história?", ("À noite.", "Pela manhã.", "À tarde."), 0,
             "O assobio foi ouvido à noite, quando a casa já estava em silêncio."),
            ("Em uma das versões contadas pela avó, em que a Matinta se transforma?", ("Em peixe.", "Em pássaro.", "Em onça."), 1,
             "Em uma versão, ela vira pássaro. Em outra, a ave acompanha a senhora."),
        ],
    },
]
TOTAL_PERGUNTAS = sum(len(f["perguntas"]) for f in FASES)
PONTOS_POR_ACERTO = 10
