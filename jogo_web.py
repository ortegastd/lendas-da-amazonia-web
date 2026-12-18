"""Interface Python do navegador. JS só apresenta os pixels e transporta eventos."""
from logica import Partida
from renderizador import Renderizador
from controle import Controle

def tocar_assobio():
    from js import tocar_som
    tocar_som("assobio")

p = Partida()
r = Renderizador(p)
controle = Controle(p, r, tocar_assobio)

def frame():
    return r.render().tobytes()

def clique(x, y):
    botao = controle.botao_no_ponto(x, y)
    if botao and controle.executar(botao.acao):
        return frame()
    return None

def tecla(nome):
    acao = controle.acao_tecla(nome)
    if acao and controle.executar(acao):
        return frame()
    return None

def hover(x, y):
    botao = controle.botao_no_ponto(x, y)
    acao = botao.acao if botao else None
    if acao != r.hover:
        r.hover = acao
        return frame()
    return None

def cursor_ativo():
    return r.hover is not None
