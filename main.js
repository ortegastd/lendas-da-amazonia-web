"use strict";
// Pyodide e Pillow vêm na pasta pyodide/, com versões fixadas.
const PYODIDE_VERSION = "0.26.4";
const PYODIDE_DIR = new URL("./pyodide/", document.baseURI).href;
const W = 960, H = 720;
const $ = id => document.getElementById(id);
const canvas = $("jogo"), ctx = canvas.getContext("2d", {alpha:false});
const controls = $("controles"), musicButton = $("musica");
let pyodide, game, iniciou = false, ready = false;
let assobio, musica, musicaLigada = true, assobiando = false;
let musicURL;
const percent = (value, message) => {
    $("progresso").value = value;
    $("porcentagem").textContent = value + "%";
    $("mensagem").textContent = message;
};
function erro(e) {
    console.error("Falha no jogo:", e);
    iniciou = false;
    ready = false;
    canvas.hidden = true;
    controls.hidden = true;
    $("girar").hidden = true;
    $("carregamento").hidden = false;
    $("mensagem").textContent = "Não foi possível carregar o jogo. Verifique a conexão e recarregue a página.";
    $("progresso").hidden = $("porcentagem").hidden = $("comecar").hidden = true;
    $("recarregar").hidden = false;
}
function carregarScript(url) {
    return new Promise((resolve,reject)=>{
        const s = document.createElement("script");
        s.src = url;
        let timer = setTimeout(()=>{s.remove();reject(new Error("Tempo excedido ao carregar Pyodide"));},60000);
        s.onload = ()=>{clearTimeout(timer);resolve();};
        s.onerror = ()=>{clearTimeout(timer);reject(new Error("Não foi possível carregar Pyodide"));};
        document.head.appendChild(s);
    });
}
async function baixar(url) {
    const controller = new AbortController();
    const timeout = setTimeout(()=>controller.abort(),60000);
    try {
        const r = await fetch(url,{signal:controller.signal});
        if (!r.ok) throw new Error("Arquivo indisponível: "+url+" ("+r.status+")");
        return new Uint8Array(await r.arrayBuffer());
    } finally {clearTimeout(timeout);}
}
function renderizar(frame) {
    if (frame == null) return false;
    // Copia a memória Python antes de liberar a visão do buffer WASM.
    let buffer;
    try {
        buffer = frame.getBuffer("u8");
        const rgba = new Uint8ClampedArray(buffer.data);
        ctx.putImageData(new ImageData(rgba,W,H),0,0);
    } finally {
        if (buffer) buffer.release();
        frame.destroy();
    }
    return true;
}
function redimensionar() {
    if (canvas.hidden) return;
    const palco = $("palco").getBoundingClientRect();
    const cw = palco.width, ch = palco.height;
    let h = ch, top = 0;
    const escala = Math.min(cw/W,ch/H);
    const lado = (cw-W*escala)/2, vertical = (ch-H*escala)/2;
    const larguraControles = controls.offsetWidth+12;
    // Prioriza usar as barras existentes. Só reserva faixa quando não há espaço.
    if (lado < larguraControles && vertical < 46) {top=46; h=Math.max(1,ch-top);}
    const dpr = window.devicePixelRatio || 1;
    let u = Math.floor(Math.min(cw/4,h/3)*dpr)/dpr;
    if (u<=0) u=Math.min(cw/4,h/3);
    const w = u*4, height = u*3;
    canvas.style.width=w+"px"; canvas.style.height=height+"px";
    canvas.style.left=(cw-w)/2+"px";
    canvas.style.top=top+(h-height)/2+"px";
    $("girar").hidden=!(iniciou && ch>cw && matchMedia("(pointer: coarse)").matches);
}
window.addEventListener("resize",redimensionar);
document.addEventListener("fullscreenchange",redimensionar);
function coordenadas(e) {
    const r = canvas.getBoundingClientRect();
    return [(e.clientX-r.left)*W/r.width,(e.clientY-r.top)*H/r.height];
}
function chamar(nome,...args) {
    if (!iniciou) return;
    try {
        const f=game[nome];
        try {return renderizar(f(...args));}
        finally {f.destroy();}
    } catch(e) {erro(e);}
}
canvas.addEventListener("pointerdown", e=>{
    if (!iniciou || !e.isPrimary || e.button!==0) return;
    e.preventDefault();
    if (e.pointerType==="touch") chamar("hover",-1,-1);
    chamar("clique",...coordenadas(e));
    canvas.style.cursor="";
});
canvas.addEventListener("pointermove", e=>{
    if (e.pointerType!=="mouse" || !matchMedia("(any-hover: hover)").matches) return;
    if(chamar("hover",...coordenadas(e))) {
        const f=game.cursor_ativo;
        try {canvas.style.cursor=f()?"pointer":"";} finally {f.destroy();}
    }
});
canvas.addEventListener("pointerleave",()=>{chamar("hover",-1,-1);canvas.style.cursor="";});
document.addEventListener("contextmenu", e=>e.preventDefault());
document.addEventListener("dblclick", e=>e.preventDefault());
async function alternarTelaCheia(){
    try {
        if(document.fullscreenElement) await document.exitFullscreen();
        else if(document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen();
    } catch (_) {/* Algumas plataformas não oferecem tela cheia. */}
}
$("tela-cheia").addEventListener("click", alternarTelaCheia);
if(!document.documentElement.requestFullscreen) $("tela-cheia").hidden=true;
document.addEventListener("keydown",e=>{
    if (!iniciou || e.ctrlKey || e.altKey || e.metaKey) return;
    const key=e.key.toLowerCase();
    if (!["a","b","c","1","2","3","r","s","m","enter"," ","f11","escape"].includes(key)) return;
    if (key==="escape") return; // saída nativa da tela cheia
    e.preventDefault();
    if(e.repeat) return;
    if(key==="f11") alternarTelaCheia();
    else if(key==="m") alternarMusica();
    else chamar("tecla",key);
});
function volumeMusica() {
    try {if(musica) musica.volume=assobiando?0.13:0.35;} catch (_) {}
}
function tocarMusica(){
    if(!musica || !musicaLigada || document.hidden || !iniciou) return;
    try {musica.play().catch(()=>{});} catch (_) {}
}
function alternarMusica() {
    if(!musica) return;
    musicaLigada=!musicaLigada;
    musicButton.setAttribute("aria-pressed",String(musicaLigada));
    if(musicaLigada) tocarMusica(); else musica.pause();
}
musicButton.addEventListener("click",alternarMusica);
document.addEventListener("visibilitychange",()=>{
    if(document.hidden) {if(musica) musica.pause();}
    else tocarMusica();
});
function terminarAssobio(){assobiando=false;volumeMusica();}
window.tocar_som = function(nome){
    if(nome!=="assobio" || !assobio || !iniciou) return;
    try {
        assobio.currentTime=0;
        assobiando=true;volumeMusica();
        assobio.play().catch(terminarAssobio);
    } catch (_) {terminarAssobio();}
};
async function prepararAudio(){
    try {
        assobio=new Audio("./assets/assobio.wav");
        assobio.preload="auto";
        assobio.addEventListener("ended",terminarAssobio);
        assobio.addEventListener("error",terminarAssobio);
    } catch (_) {assobio=null;}
    // Um arquivo vazio é o marcador opcional de ausência de música.
    try {
        const bytes=await baixar("./assets/musica.ogg");
        if(!bytes.length) return;
        musicURL=URL.createObjectURL(new Blob([bytes],{type:"audio/ogg"}));
        musica=new Audio(musicURL);
        musica.loop=true;volumeMusica();
        musica.addEventListener("error",()=>{
            musicButton.hidden=true;
            musica=null;
            redimensionar();
        });
        musicButton.hidden=false;
        musicButton.setAttribute("aria-pressed","true");
    } catch (_) {/* Sem música opcional: a partida continua. */}
}
$("comecar").addEventListener("click",()=>{
    if(!ready || iniciou) return;
    iniciou=true;
    $("carregamento").hidden=true;
    canvas.hidden=false; controls.hidden=false;
    redimensionar();
    canvas.focus({preventScroll:true});
    // Desbloqueio de áudio no gesto real, sem tocar o assobio no menu.
    if(assobio) {
        try {
            assobio.muted=true;
            assobio.play().then(()=>{
                if(!assobiando){assobio.pause();assobio.currentTime=0;}
                assobio.muted=false;
            }).catch(()=>{assobio.muted=false;});
        } catch (_) {assobio.muted=false;}
    }
    tocarMusica();
});
$("recarregar").addEventListener("click",()=>location.reload());
async function iniciar(){
    try {
        percent(5,"Carregando Python…");
        await carregarScript(new URL("pyodide.js",PYODIDE_DIR).href);
        pyodide=await loadPyodide({indexURL:PYODIDE_DIR});
        if(pyodide.version!==PYODIDE_VERSION) throw new Error("Versão incorreta do Pyodide");
        percent(35,"Carregando Pillow…");
        await pyodide.loadPackage("Pillow");
        percent(60,"Carregando artes e arquivos do jogo…");
        const arquivos=JSON.parse(new TextDecoder().decode(await baixar("./arquivos.json")));
        pyodide.FS.mkdirTree("/jogo/assets");
        let n=0;
        // Pequenos lotes paralelos evitam congestionamento em conexão móvel.
        for(let i=0;i<arquivos.length;i+=6){
            await Promise.all(arquivos.slice(i,i+6).map(async path=>{
                pyodide.FS.writeFile("/jogo/"+path,await baixar("./"+path));
                percent(60+Math.floor(35*++n/arquivos.length),"Carregando artes e arquivos do jogo…");
            }));
        }
        pyodide.runPython("import sys; sys.path.insert(0, '/jogo')");
        game=pyodide.pyimport("jogo_web");
        const f=game.frame;
        try {renderizar(f());} finally {f.destroy();}
        await prepararAudio();
        percent(100,"Tudo pronto!");
        ready=true;
        $("comecar").hidden=false;
        $("comecar").focus({preventScroll:true});
    } catch(e) {erro(e);}
}
iniciar();
