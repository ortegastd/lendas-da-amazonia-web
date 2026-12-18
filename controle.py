"""Comandos comuns da janela Tkinter e da interface web; lógica original."""
class Controle:
    def __init__(self, partida, renderizador, tocar_assobio):
        self.p = partida
        self.r = renderizador
        self.tocar_assobio = tocar_assobio

    def botao_no_ponto(self, x, y):
        return next((b for b in self.r.botoes if b.contem(x,y)), None)

    def _som(self):
        try:
            self.tocar_assobio()
        except Exception:
            # Uma falha do equipamento/interface de áudio não afeta a partida.
            pass

    def executar(self, acao):
        # Não permite que atalhos disparem ações invisíveis ou desativadas.
        if not any(b.acao == acao and b.ativo for b in self.r.botoes):
            return False
        p = self.p
        fase_anterior = p.fase
        if acao == "assobio":
            self._som()
            return False
        if acao in ("jogar", "novamente"): p.jogar()
        elif acao == "continuar": p.iniciar_quiz()
        elif acao == "reler": p.reler()
        elif acao.startswith("resposta"): p.responder(int(acao[-1]))
        elif acao == "proxima": p.proxima()
        if p.fase == 3 and p.fase != fase_anterior and p.tela == "historia":
            self._som()
        self.r.hover = None
        return True

    def acao_tecla(self, tecla):
        tecla = tecla.lower()
        if tecla in ("a","b","c","1","2","3"):
            return "resposta" + str("abc".index(tecla) if tecla in "abc" else int(tecla)-1)
        if tecla == "r": return "reler"
        if tecla == "s": return "assobio"
        if tecla in ("return","space","enter"," "):
            return {"menu":"jogar","historia":"continuar","quiz":"proxima","resultado":"novamente"}[self.p.tela]
        return None
