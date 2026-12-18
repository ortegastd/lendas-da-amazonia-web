"""Lendas da Amazônia: interface gráfica 4:3, com imagens pixel art e navegação por mouse/teclado."""
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from conteudo import FASES, TOTAL_PERGUNTAS, PONTOS_POR_ACERTO
from logica import Partida

BASE = Path(__file__).resolve().parent / "assets"
W, H = 960, 720
NEAREST = Image.Resampling.NEAREST
WHITE = "#fffaf0"
GOLD = "#ffce6d"
MUTED = "#e3c7a3"

@dataclass(frozen=True)
class Botao:
    acao: str
    area: tuple
    ativo: bool = True

    def contem(self, x, y):
        a,b,c,d = self.area
        return self.ativo and a <= x <= c and b <= y <= d

@lru_cache(maxsize=None)
def carregar(nome):
    return Image.open(BASE / f"{nome}.png").convert("RGBA")

@lru_cache(maxsize=128)
def fonte(tamanho, negrito=False):
    nome = "DejaVuSansMono-Bold.ttf" if negrito else "DejaVuSansMono.ttf"
    return ImageFont.truetype(str(BASE / nome), tamanho)

def quebrar(texto, largura, f):
    """Quebra por palavras sem alterar caracteres, pontuação ou acentos."""
    linhas, linha = [], ""
    for palavra in texto.split():
        candidata = f"{linha} {palavra}" if linha else palavra
        if f.getlength(candidata) <= largura:
            linha = candidata
        else:
            if linha: linhas.append(linha)
            linha = palavra
    if linha: linhas.append(linha)
    return linhas

def texto(img, valor, x, y, tamanho=24, cor=WHITE, negrito=False, centro=False):
    ImageDraw.Draw(img).text((x,y),valor,font=fonte(tamanho,negrito),fill=cor,
                             anchor="mt" if centro else "lt")

def paragrafo(img, valor, area, tamanho=22, min_tamanho=17, cor=WHITE, negrito=False, centro=False):
    x,y,x2,y2=area
    for s in range(tamanho,min_tamanho-1,-1):
        f=fonte(s,negrito); lh=int(s*1.34)
        linhas=quebrar(valor,x2-x,f)
        altura=len(linhas)*lh
        if altura<=y2-y: break
    if altura>y2-y:
        raise ValueError(f"Texto excede espaço: {valor[:45]}")
    top=y+(y2-y-altura)//2
    for i,linha in enumerate(linhas):
        texto(img,linha,(x+x2)//2 if centro else x,top+i*lh,s,cor,negrito,centro)

def encaixar(img, nome, area):
    """Contém a imagem no retângulo sem distorcer sua proporção."""
    x,y,x2,y2=area
    p=carregar(nome)
    escala=min((x2-x)/p.width,(y2-y)/p.height)
    sz=(max(1,round(p.width*escala)),max(1,round(p.height*escala)))
    p=p.resize(sz,NEAREST)
    img.alpha_composite(p,(x+(x2-x-sz[0])//2,y+(y2-y-sz[1])//2))

@lru_cache(maxsize=150)
def moldura(nome,w,h):
    """Redimensionamento em nove partes: conserva cantos e folhas da arte original."""
    base=carregar(nome)
    bw,bh=base.size
    # Bordas externas/cantos ficam em escala uniforme; centro alonga sem deformar as folhas.
    if nome=="caixa":
        l=r=int(bw*.091); t=int(bh*.34); b=int(bh*.13)
        escala=min(.64,(h-8)/(t+b+5),(w-8)/(l+r+5))
    else:
        l=r=int(bw*.10); t=b=int(bh*.23)
        escala=min(.34,(h-8)/(t+b+5),(w-8)/(l+r+5))
    sl,sr,st,sb=[max(1,round(v*escala)) for v in (l,r,t,b)]
    sx=[0,l,bw-r,bw]; sy=[0,t,bh-b,bh]
    dx=[0,sl,w-sr,w]; dy=[0,st,h-sb,h]
    out=Image.new("RGBA",(w,h))
    for row in range(3):
        for col in range(3):
            pa=base.crop((sx[col],sy[row],sx[col+1],sy[row+1]))
            pa=pa.resize((dx[col+1]-dx[col],dy[row+1]-dy[row]),NEAREST)
            out.alpha_composite(pa,(dx[col],dy[row]))
    return out

def painel(img,area,tipo="caixa"):
    x,y,x2,y2=area
    img.alpha_composite(moldura(tipo,x2-x,y2-y),(x,y))

def placa(img,area,fill="#271b15",outline="#b87b29"):
    x,y,x2,y2=area
    d=ImageDraw.Draw(img)
    d.rectangle((x+3,y+3,x2-3,y2-3),fill=fill,outline="#090b09",width=3)
    d.rectangle((x+7,y+7,x2-7,y2-7),outline=outline,width=2)

def fundo(nome, escurecer=1):
    im=carregar(nome).copy().resize((W,H),NEAREST)
    if escurecer!=1:
        im=ImageEnhance.Brightness(im).enhance(escurecer)
    return im

class Renderizador:
    """Renderiza todas as telas em Pillow. A janela só apresenta a imagem e recebe eventos."""
    def __init__(self,partida):
        self.p=partida
        self.botoes=[]
        self.hover=None

    def botao(self,img,area,acao,arte=None,rotulo=None,tipo="madeira",ativo=True):
        self.botoes.append(Botao(acao,area,ativo))
        x,y,x2,y2=area
        painel(img,area,tipo)
        if self.hover==acao and ativo:
            ImageDraw.Draw(img).rectangle((x+7,y+6,x2-7,y2-6),outline=GOLD,width=2)
        if arte:
            encaixar(img,arte,(x+24,y+11,x2-24,y2-11))
        elif rotulo:
            paragrafo(img,rotulo,(x+20,y+8,x2-20,y2-8),24,17,WHITE,True,True)

    def hud(self,img):
        p=self.p
        placa(img,(18,14,942,80))
        texto(img,f"FASE {p.fase+1}/4",39,29,19,GOLD,True)
        texto(img,p.atual["nome"],172,27,25,WHITE,True)
        texto(img,f"PONTOS {p.pontos:03d}/120",697,30,19,GOLD,True)
        # Quatro pequenos indicadores do progresso de fases.
        d=ImageDraw.Draw(img)
        for i in range(4):
            x=39+i*30
            d.rectangle((x,56,x+23,61),fill="#f5b64f" if i<=p.fase else "#62482d")

    def cena(self,limite):
        p=self.p; img=fundo(p.atual["cenario"])
        if p.fase==0:
            encaixar(img,"pegadas",(345,limite-60,605,limite-2))
        if p.tela=="historia":
            encaixar(img,p.atual["personagem"],(600,92,855,limite-8))
        else:
            encaixar(img,p.atual["personagem"],(650,85,870,limite-5))
        self.hud(img)
        return img

    def menu(self):
        img=fundo("menu",.79)
        encaixar(img,"titulo",(86,62,874,315))
        # Four portraits from the previously created artwork.
        for i,(a,x) in enumerate(zip(("curupira","iara","boto","matinta"),(125,300,475,650))):
            encaixar(img,a,(x,320,x+185,523))
        placa(img,(229,534,731,581))
        texto(img,"4 LENDAS  •  12 PERGUNTAS",480,550,22,GOLD,True,True)
        self.botao(img,(327,600,633,680),"jogar","jogar")
        return img

    def historia(self):
        p=self.p; img=self.cena(390)
        if p.fase==3:
            placa(img,(44,329,625,374))
            texto(img,"Um assobio longo e agudo vem do telhado.",64,344,17,WHITE)
            self.botao(img,(44,272,268,322),"assobio",rotulo="OUVIR ASSOBIO")
        painel(img,(38,376,922,632))
        texto(img,p.atual["titulo"],480,425,25,GOLD,True,True)
        paragrafo(img,p.atual["historia"],(77,457,883,611),22,18)
        if p.releitura:
            self.botao(img,(278,638,682,702),"continuar",rotulo="VOLTAR AO QUIZ")
        else:
            self.botao(img,(288,638,672,702),"continuar","iniciar")
        return img

    def quiz(self):
        p=self.p; img=self.cena(233)
        pergunta,alternativas,correta,explicacao=p.pergunta
        escolha=p.escolha
        numero=p.fase*3+p.questao+1
        painel(img,(38,198,922,335))
        texto(img,f"PERGUNTA {numero:02d}/{TOTAL_PERGUNTAS}",70,243,17,GOLD,True)
        paragrafo(img,pergunta,(70,267,890,323),25,19,WHITE,True)
        for i,alt in enumerate(alternativas):
            y=345+i*60
            estilo="madeira"
            if escolha is not None:
                estilo="verde" if i==correta else ("vermelho" if i==escolha else "cinza")
            area=(54,y,906,y+56)
            self.botoes.append(Botao(f"resposta{i}",area,escolha is None))
            painel(img,area,estilo)
            if self.hover==f"resposta{i}" and escolha is None:
                ImageDraw.Draw(img).rectangle((64,y+7,896,y+49),outline=GOLD,width=2)
            texto(img,chr(65+i)+")",100,y+17,24,GOLD if escolha is None else WHITE,True)
            texto(img,alt,160,y+17,23,WHITE)
            if escolha is not None and i==correta:
                texto(img,"CORRETA",758,y+20,15,"#d6ffb4",True)
            elif escolha is not None and i==escolha:
                texto(img,"ESCOLHIDA",737,y+20,15,"#ffd3ca",True)
        if escolha is not None:
            painel(img,(38,529,922,636))
            encaixar(img,"acertou" if escolha==correta else "errou",(64,558,248,621))
            paragrafo(img,explicacao,(269,558,887,623),20,18)
            self.botao(img,(590,644,922,704),"proxima",
                       "ver" if numero==TOTAL_PERGUNTAS else "proxima")
        else:
            placa(img,(38,537,922,625))
            texto(img,"Use as pistas da história para escolher A, B ou C.",480,569,19,MUTED,False,True)
        self.botao(img,(38,644,356,704),"reler","reler")
        if p.fase==3 and escolha is None:
            self.botao(img,(624,644,922,704),"assobio",rotulo="OUVIR ASSOBIO")
        return img

    def resultado(self):
        p=self.p; img=fundo("menu",.66)
        encaixar(img,"resultado",(75,34,885,150))
        painel(img,(61,161,899,591))
        texto(img,"PONTUAÇÃO",480,194,20,GOLD,True,True)
        texto(img,f"{p.pontos} / 120",480,228,66,WHITE,True,True)
        texto(img,f"{p.acertos} de {TOTAL_PERGUNTAS} respostas corretas",480,310,24,WHITE,False,True)
        for i,f in enumerate(FASES):
            y=357+i*35
            texto(img,f["nome"],105,y,20,WHITE)
            texto(img,f"{p.acertos_fase(i)}/3",800,y,20,GOLD,True,True)
            d=ImageDraw.Draw(img)
            for j in range(3):
                a=630+j*40
                d.rectangle((a,y+3,a+31,y+17),fill="#90d65e" if j<p.acertos_fase(i) else "#654e42",outline="#201711",width=2)
        paragrafo(img,"As lendas podem ganhar versões diferentes entre comunidades. Preserve a floresta e valorize as histórias da Amazônia.",
                  (99,505,861,570),19,17,MUTED,False,True)
        self.botao(img,(215,615,745,696),"novamente","novamente")
        return img

    def render(self):
        self.botoes=[]
        return getattr(self,self.p.tela)()
