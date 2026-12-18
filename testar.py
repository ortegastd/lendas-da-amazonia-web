"""Testes automatizados da mecânica e da renderização (sem abrir uma janela)."""
import unittest
from logica import Partida
from conteudo import FASES, TOTAL_PERGUNTAS
from jogo import Renderizador, W, H

class Tests(unittest.TestCase):
    def test_gabarito(self):
        self.assertEqual(TOTAL_PERGUNTAS,12)
        self.assertEqual([q[2] for f in FASES for q in f["perguntas"]],
                         [1,0,2,2,0,1,1,0,2,2,0,1])

    def test_todas_corretas(self):
        p=Partida(); p.jogar()
        for i in range(4):
            self.assertEqual(p.tela,"historia")
            self.assertEqual(p.fase,i)
            p.iniciar_quiz()
            for j in range(3):
                self.assertEqual(p.questao,j)
                correta=p.pergunta[2]
                self.assertTrue(p.responder(correta))
                self.assertFalse(p.responder(correta))
                self.assertFalse(p.responder((correta+1)%3))
                p.proxima()
        self.assertEqual(p.tela,"resultado")
        self.assertEqual(p.acertos,12)
        self.assertEqual(p.pontos,120)
        p.jogar()
        self.assertEqual((p.fase,p.questao,p.pontos,p.tela),(0,0,0,"historia"))

    def test_todas_erradas(self):
        p=Partida(); p.jogar()
        for _ in range(4):
            p.iniciar_quiz()
            for _ in range(3):
                p.responder((p.pergunta[2]+1)%3)
                p.proxima()
        self.assertEqual(p.tela,"resultado")
        self.assertEqual(p.pontos,0)
        self.assertEqual(len(p.respostas),12)

    def test_releitura_e_clique_duplo(self):
        p=Partida(); p.jogar(); p.iniciar_quiz()
        p.proxima()
        self.assertEqual(p.questao,0)
        p.reler(); self.assertTrue(p.releitura)
        self.assertFalse(p.responder(1))
        p.iniciar_quiz(); p.responder(1)
        self.assertEqual(p.pontos,10)
        p.reler(); p.iniciar_quiz()
        self.assertEqual(p.escolha,1)
        self.assertFalse(p.responder(0))
        self.assertEqual(p.pontos,10)
        p.proxima()
        self.assertEqual(p.questao,1)
        p.proxima(); self.assertEqual(p.questao,1)

    def test_renderizacao_de_todas_as_telas(self):
        p=Partida(); r=Renderizador(p)
        self.assertEqual(r.render().size,(W,H))
        p.jogar()
        for _ in range(4):
            self.assertEqual(r.render().size,(W,H))
            p.iniciar_quiz()
            for j in range(3):
                self.assertEqual(r.render().size,(W,H))
                self.assertEqual(sum(b.ativo for b in r.botoes if b.acao.startswith("resposta")),3)
                p.reler(); self.assertEqual(r.render().size,(W,H)); p.iniciar_quiz()
                p.responder((p.pergunta[2]+j)%3)
                self.assertEqual(r.render().size,(W,H))
                self.assertEqual(sum(b.ativo for b in r.botoes if b.acao.startswith("resposta")),0)
                p.proxima()
        self.assertEqual(r.render().size,(W,H))
        self.assertEqual(p.pontos,40)

if __name__=="__main__":
    unittest.main(verbosity=2)
