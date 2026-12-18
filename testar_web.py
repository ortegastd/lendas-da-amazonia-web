"""Teste Playwright real, sem build, servindo o site numa subpasta como GitHub Pages.

Instale: python -m pip install playwright Pillow
          python -m playwright install chromium
Execute: python testar_web.py
Opcional: CHROMIUM_EXECUTAVEL=/caminho/chrome, SAIDA_TESTES=/caminho/capturas
"""
from pathlib import Path
import base64
import io
import json
import os
import socket
import subprocess
import sys
import time
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

from logica import Partida
from renderizador import Renderizador

ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get("SAIDA_TESTES", str(ROOT.parent/"evidencias-testes"))).resolve()
OUT.mkdir(parents=True, exist_ok=True)
GABARITO = [1,0,2,2,0,1,1,0,2,2,0,1]
# Primeiro acerto e segundo erro, depois alternados: 6 acertos, 60 pontos.
RESPOSTAS = [g if i%2==0 else (g+1)%3 for i,g in enumerate(GABARITO)]
STATE = """pyodide.runPython('import json; json.dumps(dict(tela=jogo_web.p.tela, fase=jogo_web.p.fase, questao=jogo_web.p.questao, pontos=jogo_web.p.pontos, acertos=jogo_web.p.acertos, escolha=jogo_web.p.escolha, respostas=len(jogo_web.p.respostas), releitura=jogo_web.p.releitura))')"""

def estado(page):
    return json.loads(page.evaluate(STATE.replace("import json;", "import json, jogo_web;")))

def checar_canvas(page):
    r = page.locator("#jogo").bounding_box()
    v = page.viewport_size
    assert r and r["width"] > 0 and r["height"] > 0
    assert abs(r["width"]/r["height"]-4/3) < 0.01, r
    assert r["x"] >= -0.5 and r["y"] >= -0.5, r
    assert r["x"]+r["width"] <= v["width"]+0.5 and r["y"]+r["height"] <= v["height"]+0.5, r
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight")
    return r

def tocar(page,x,y,touch=False,duplo=False):
    r = checar_canvas(page)
    x = r["x"]+x*r["width"]/960
    y = r["y"]+y*r["height"]/720
    if touch:
        page.touchscreen.tap(x,y)
        if duplo: page.touchscreen.tap(x,y)
    else:
        if duplo: page.mouse.dblclick(x,y,delay=10)
        else: page.mouse.click(x,y)

def comparar(page, p):
    url = page.evaluate("document.getElementById('jogo').toDataURL('image/png')")
    web = Image.open(io.BytesIO(base64.b64decode(url.split(",")[1]))).convert("RGBA")
    native = Renderizador(p).render()
    assert web.size==native.size==(960,720)
    diff = ImageChops.difference(web,native)
    hist = diff.convert("RGB").getdata()
    iguais = sum(px==(0,0,0) for px in hist)
    pct = 100*iguais/(960*720)
    mae = sum(ImageStat.Stat(diff).mean)/4
    assert pct >= 95 and mae <= 2, (pct,mae)
    return pct,mae

def executar(browser, url, nome, vw, vh, touch):
    context=browser.new_context(viewport={"width":vw,"height":vh},is_mobile=touch,has_touch=touch,device_scale_factor=2 if touch else 1)
    page=context.new_page()
    erros=[]
    page.on("console",lambda m: erros.append(m.text) if m.type=="error" else None)
    page.on("pageerror",lambda e: erros.append(str(e)))
    page.on("requestfailed",lambda r: erros.append(f"Falha de requisição: {r.url}: {r.failure}"))
    page.on("response",lambda r: erros.append(f"HTTP {r.status}: {r.url}") if r.status>=400 else None)
    t=time.monotonic()
    page.goto(url,wait_until="load")
    page.locator("#comecar").wait_for(state="visible",timeout=90000)
    carregamento=time.monotonic()-t
    assert page.locator("#porcentagem").inner_text()=="100%"
    assert page.evaluate("pyodide.version")=="0.26.4"
    assert page.evaluate("pyodide.runPython('import PIL; PIL.__version__')")=="10.2.0"
    if touch: page.locator("#comecar").tap()
    else: page.locator("#comecar").click()
    assert estado(page)["tela"]=="menu"
    menu_caixa=checar_canvas(page)
    assert page.locator("#girar").is_visible()==(touch and vh>vw)
    assert page.locator("#musica").is_hidden()
    page.screenshot(path=OUT/f"{nome}_menu.png")
    comparacao=comparar(page,Partida())
    # Registra os gatilhos sem substituir a implementação de áudio.
    page.evaluate("""() => { window.sonsTeste=[]; const original=window.tocar_som;
        window.tocar_som=(nome)=>{window.sonsTeste.push(nome); original(nome);}; }""")
    tocar(page,480,640,touch)
    assert estado(page)["tela"]=="historia"
    n=0
    for fase in range(4):
        s=estado(page)
        assert (s["tela"],s["fase"],s["questao"])==("historia",fase,0),s
        if fase==3:
            page.screenshot(path=OUT/f"{nome}_historia_fase4.png")
            assert page.evaluate("window.sonsTeste.length")==1
            if touch: tocar(page,156,297,True)
            else: page.keyboard.press("s")
            assert page.evaluate("window.sonsTeste.length")==2
        if touch or fase%2==0: tocar(page,480,670,touch)
        else: page.keyboard.press("Enter")
        assert estado(page)["tela"]=="quiz"
        if fase==3:
            tocar(page,760,673,touch)
            assert page.evaluate("window.sonsTeste.length")==3
        for questao in range(3):
            s=estado(page)
            assert (s["fase"],s["questao"],s["escolha"])==(fase,questao,None),s
            alternativa=RESPOSTAS[n]
            if n==0:
                tocar(page,460,373+60*alternativa,touch,duplo=True)
            elif touch or n%3==0:
                tocar(page,460,373+60*alternativa,touch)
            elif n%3==1:
                page.keyboard.press("abc"[alternativa])
            else:
                page.keyboard.press(str(alternativa+1))
            s=estado(page)
            assert s["respostas"]==n+1 and s["pontos"]==10*((n+2)//2),s
            assert s["escolha"]==alternativa
            if n==0:
                page.screenshot(path=OUT/f"{nome}_feedback.png")
                # Tentar outra alternativa não troca resposta nem duplica pontos.
                tocar(page,460,373+60*((alternativa+1)%3),touch)
                assert estado(page)==s
                if touch: tocar(page,190,674,True)
                else: page.keyboard.press("r")
                assert estado(page)["releitura"] and estado(page)["pontos"]==10
                if touch: tocar(page,480,670,True)
                else: page.keyboard.press("Space")
                assert estado(page)==s
            if touch or n%2==0: tocar(page,750,674,touch)
            else: page.keyboard.press("Space")
            n+=1
    s=estado(page)
    assert (s["tela"],s["pontos"],s["acertos"],s["respostas"])==("resultado",60,6,12),s
    checar_canvas(page)
    page.screenshot(path=OUT/f"{nome}_resultado.png")
    if touch: tocar(page,480,655,True)
    else: page.keyboard.press("Enter")
    s=estado(page)
    assert (s["tela"],s["fase"],s["questao"],s["pontos"],s["acertos"],s["respostas"])==("historia",0,0,0,0,0),s
    if not touch and page.locator("#tela-cheia").is_visible():
        page.keyboard.press("F11")
        page.wait_for_function("document.fullscreenElement !== null")
        checar_canvas(page)
        page.locator("#tela-cheia").click()
        page.wait_for_function("document.fullscreenElement === null")
    page.wait_for_timeout(200)
    assert not erros, erros
    context.close()
    resultado={"viewport":nome,"dimensoes":[vw,vh],"carregamento_s":round(carregamento,2),"canvas_menu":menu_caixa,
               "pixels_iguais_pct":round(comparacao[0],5),"erro_medio_rgba":round(comparacao[1],5),
               "respostas":12,"acertos":6,"pontos":60,"releitura":True,"clique_duplo":True,"reinicio":True,"gatilhos_assobio":3,"erros_console":erros}
    print(json.dumps(resultado,ensure_ascii=False),flush=True)
    return resultado

def main():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    server=subprocess.Popen([sys.executable,"-m","http.server",str(port),"--bind","127.0.0.1"],cwd=ROOT.parent,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        time.sleep(0.5)
        with sync_playwright() as pw:
            options={"args":["--no-sandbox"]}
            if os.environ.get("CHROMIUM_EXECUTAVEL"): options["executable_path"]=os.environ["CHROMIUM_EXECUTAVEL"]
            browser=pw.chromium.launch(**options)
            print("Chromium:",browser.version,flush=True)
            url=f"http://127.0.0.1:{port}/{ROOT.name}/"
            resultados=[executar(browser,url,*v) for v in [("paisagem",844,390,True),("retrato",390,844,True),("notebook",1366,768,False)]]
            browser.close()
        (OUT/"resultados.json").write_text(json.dumps(resultados,ensure_ascii=False,indent=2),encoding="utf-8")
        print("PASSARAM: 3 viewports, 12 capturas, fluxo completo, pixel e console.",flush=True)
    finally:
        server.terminate(); server.wait()

if __name__=="__main__":
    main()
