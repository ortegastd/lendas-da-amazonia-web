"""Máquina de estados: controla o fluxo e impede pontuação duplicada."""
from conteudo import FASES, TOTAL_PERGUNTAS, PONTOS_POR_ACERTO

class Partida:
    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.tela = "menu"
        self.fase = 0
        self.questao = 0
        self.respostas = {}
        self.releitura = False

    def jogar(self):
        self.reiniciar()
        self.tela = "historia"

    @property
    def atual(self):
        return FASES[self.fase]

    @property
    def pergunta(self):
        return self.atual["perguntas"][self.questao]

    @property
    def escolha(self):
        return self.respostas.get((self.fase, self.questao))

    @property
    def acertos(self):
        return sum(1 for (f, q), resposta in self.respostas.items()
                   if resposta == FASES[f]["perguntas"][q][2])

    @property
    def pontos(self):
        return self.acertos * PONTOS_POR_ACERTO

    def acertos_fase(self, fase):
        return sum(1 for (f, q), r in self.respostas.items()
                   if f == fase and r == FASES[f]["perguntas"][q][2])

    def iniciar_quiz(self):
        if self.tela == "historia":
            self.tela = "quiz"
            self.releitura = False

    def reler(self):
        if self.tela == "quiz":
            self.tela = "historia"
            self.releitura = True

    def responder(self, alternativa):
        # A mesma questão pode ser contabilizada UMA única vez.
        if self.tela != "quiz" or self.escolha is not None or alternativa not in (0, 1, 2):
            return False
        self.respostas[(self.fase, self.questao)] = alternativa
        return True

    def proxima(self):
        if self.tela != "quiz" or self.escolha is None:
            return
        if self.questao + 1 < len(self.atual["perguntas"]):
            self.questao += 1
        elif self.fase + 1 < len(FASES):
            self.fase += 1
            self.questao = 0
            self.tela = "historia"
        else:
            self.tela = "resultado"
