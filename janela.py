"""Janela nativa Tkinter e áudio do computador."""
import sys
import shutil
import subprocess
from renderizador import BASE, W, H, NEAREST, Renderizador
from logica import Partida
from controle import Controle

def tocar_assobio():
    caminho=str(BASE/"assobio.wav")
    if sys.platform=="win32":
        import winsound
        winsound.PlaySound(caminho,winsound.SND_FILENAME|winsound.SND_ASYNC)
    else:
        for prog in ("afplay","paplay","aplay"):
            if shutil.which(prog):
                subprocess.Popen([prog,caminho],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                break

class Janela:
    def __init__(self,root):
        import tkinter as tk
        from PIL import ImageTk
        self.root=root
        self.ImageTk=ImageTk
        self.p=Partida()
        self.r=Renderizador(self.p)
        self.controle=Controle(self.p,self.r,tocar_assobio)
        self.canvas=tk.Canvas(root,bg="#080e0d",highlightthickness=0)
        self.canvas.pack(fill="both",expand=True)
        root.title("Lendas da Amazônia")
        root.geometry("960x720")
        root.minsize(640,480)
        self.fullscreen=False
        self.foto=None
        self.frame=self.r.render()
        self.canvas.bind("<Configure>",lambda e:self.exibir())
        self.canvas.bind("<Button-1>",self.clique)
        self.canvas.bind("<Motion>",self.mover)
        self.canvas.bind("<Leave>",lambda e:self.hover(None))
        root.bind("<KeyPress>",self.tecla)
        root.after_idle(self.exibir)

    def exibir(self):
        cw,ch=max(1,self.canvas.winfo_width()),max(1,self.canvas.winfo_height())
        self.escala=min(cw/W,ch/H)
        vw,vh=max(1,round(W*self.escala)),max(1,round(H*self.escala))
        self.offset=((cw-vw)//2,(ch-vh)//2)
        resized=self.frame.resize((vw,vh),NEAREST)
        self.foto=self.ImageTk.PhotoImage(resized)
        self.canvas.delete("all")
        self.canvas.create_image(*self.offset,anchor="nw",image=self.foto)

    def atualizar(self):
        self.frame=self.r.render()
        self.exibir()

    def botao_no_ponto(self,event):
        if not hasattr(self,"offset"): return None
        x=(event.x-self.offset[0])/self.escala
        y=(event.y-self.offset[1])/self.escala
        return self.controle.botao_no_ponto(x,y)

    def hover(self,acao):
        if self.r.hover!=acao:
            self.r.hover=acao
            self.canvas.config(cursor="hand2" if acao else "")
            self.atualizar()

    def mover(self,event):
        b=self.botao_no_ponto(event)
        self.hover(b.acao if b else None)

    def clique(self,event):
        b=self.botao_no_ponto(event)
        if b: self.executar(b.acao)

    def executar(self,acao):
        if self.controle.executar(acao):
            self.canvas.config(cursor="")
            self.atualizar()

    def tecla(self,event):
        tecla=event.keysym.lower()
        if tecla=="f11":
            self.fullscreen=not self.fullscreen
            self.root.attributes("-fullscreen",self.fullscreen); return
        if tecla=="escape" and self.fullscreen:
            self.fullscreen=False; self.root.attributes("-fullscreen",False); return
        acao=self.controle.acao_tecla(tecla)
        if acao: self.executar(acao)

def main():
    import tkinter as tk
    root=tk.Tk()
    Janela(root)
    root.mainloop()
