# Lendas da Amazônia — versão web

**UFRA — Campus Capitão Poço | Sistemas de Informação | NAP 2 (2026)**

Equipe: Heloiza Marques de Oliveira, Daniel Jefite Camara e Silva, Thiago Ortega Oliveira Coelho.

O mesmo jogo educativo em Python, agora executado diretamente no navegador via Pyodide (WebAssembly). A narrativa, as perguntas, as alternativas, os gabaritos, as regras, as imagens e as fontes do projeto original foram preservados. Não é necessário Python instalado no aparelho para jogar pelo link.

## 1. Como publicar gratuitamente no GitHub Pages

1. Extraia o ZIP completo. Entre na pasta `lendas-da-amazonia-web`.
2. Acesse https://github.com/ e faça login (crie uma conta, caso ainda não tenha).
3. No botão **+**, no topo, escolha **New repository**.
4. Dê o nome `lendas-da-amazonia-web`, selecione **Public** e clique em **Create repository**. Não é necessário selecionar a opção de criar README, pois o nosso já está pronto.
5. No repositório vazio, clique no link **uploading an existing file**. Se o repositório já tiver arquivos, escolha **Add file > Upload files**.
6. Abra a pasta extraída no Explorador de Arquivos. Arraste **o conteúdo de dentro dela**, inclusive as pastas `assets/` e `pyodide/`, para o GitHub. Não envie o ZIP fechado nem a pasta externa inteira. Se necessário, habilite a exibição de itens ocultos para não esquecer o arquivo `.nojekyll`. Confira se as subpastas foram preservadas.
7. Clique em **Commit changes**. A branch deve ser `main`.
8. Abra a aba **Settings**, depois **Pages** na barra lateral.
9. Em **Build and deployment**, em **Source**, escolha **Deploy from a branch**.
10. Escolha a branch **main** e a pasta **/(root)**. Clique em **Save**.
11. Aguarde o GitHub terminar a publicação. Normalmente demora alguns instantes, mas pode levar alguns minutos. Atualize a página de Settings > Pages para encontrar a URL exibida. Se necessário, consulte a aba **Actions** para verificar o progresso.
12. Abra o link no celular ou notebook, aguarde 100%, toque em **Toque para começar** e depois **Jogar**.

O endereço terá o formato (exemplo, substitua SEU-USUARIO pelo nome da sua conta):

`https://SEU-USUARIO.github.io/lendas-da-amazonia-web/`

**Conferência importante:** na aba Code do GitHub, o arquivo `index.html` deve estar no primeiro nível, junto de `README.md`, `main.js`, `arquivos.json`, `.nojekyll`, dos módulos Python e das pastas `assets/` e `pyodide/`. O arquivo `pyodide/pyodide.asm.wasm` tem cerca de 10 MB; aguarde o upload completar.

> A versão web não requer Node, npm, backend, banco de dados ou build manual. O Pyodide e seu Pillow já estão incluídos; o GitHub serve os arquivos estáticos.

Documentação oficial: https://docs.github.com/pt/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 2. Como testar no computador, antes de publicar

1. Extraia o ZIP completo.
2. Abra o terminal dentro da pasta `lendas-da-amazonia-web`. No VS Code, abra a pasta e use Terminal > New Terminal.
3. Execute:

   ```bash
   python -m http.server 8000
   ```

   No Windows, também pode usar `py -3 -m http.server 8000`.
4. Abra no navegador: http://localhost:8000/
5. Para fechar o servidor, volte ao terminal e pressione Ctrl+C.

Não abra `index.html` dando dois cliques: o navegador precisa servir os arquivos por HTTP (ou HTTPS).

**Teste no celular:** publique no GitHub Pages e abra a URL real no navegador do celular. Prefira a posição horizontal para ler melhor. A rotação não reinicia a partida.

## 3. Controles

- Mouse ou toque: clicar nas alternativas e botões.
- A, B, C ou 1, 2, 3: escolher resposta.
- Enter ou Espaço: avançar conforme a tela.
- R: reler a história quando disponível; a resposta e pontuação são mantidas.
- S: ouvir o assobio da Matinta quando disponível.
- F11 ou botão ⛶: alternar tela cheia quando o navegador oferece esse recurso. Esc: sair.
- M ou botão ♫: alternar a música opcional, se houver uma faixa.

São quatro fases, 12 perguntas e 10 pontos por acerto (máximo 120). Cada pergunta só contabiliza uma resposta. Jogar novamente volta à primeira história com o placar zerado.

## 4. Música opcional

O jogo já traz o assobio original e não precisa de música para funcionar. O arquivo `assets/musica.ogg` é um **marcador vazio** (0 bytes), incluído para evitar uma requisição 404 quando não há música. Para adicionar música:

1. Escolha uma faixa OGG que você tenha permissão para publicar.
2. Renomeie-a para `musica.ogg` e substitua o arquivo vazio dentro de `assets/`.
3. Se já publicou, envie o arquivo atualizado ao repositório. Aguarde o novo deploy. Recarregue a página.

A faixa toca em loop a aproximadamente 35%, com controle M/♫. Ela pausa quando a aba fica oculta, retoma ao voltar se estiver ligada e tem o volume reduzido durante o assobio. Sem arquivo válido, a faixa não toca; a partida continua. Alguns navegadores impõem restrições adicionais ao áudio/autoplay; use a tela **Toque para começar** e mantenha a aba em primeiro plano.

## 5. Versão Python de computador (continua disponível)

Não precisa publicar para usar a versão Tkinter. No Windows, abra `JOGAR.bat` ou, no terminal:

```bash
python -m pip install -r requirements.txt
python jogo.py
```

O computador necessita de Python 3.10 ou mais recente com Tkinter e Pillow. Esta versão usa as imagens originais; o arquivo `LEIA-ME.txt` conserva as instruções históricas da entrega anterior. As antigas prévias JPEG não foram duplicadas no site, pois não são usadas para jogar.

## 6. Arquitetura

| Arquivo | Responsabilidade |
|---|---|
| `conteudo.py`, `logica.py` | Arquivos originais, byte por byte, sem alterações |
| `renderizador.py` | Renderizador Pillow e funções de desenho extraídas sem mudanças |
| `controle.py` | Comandos e teclado compartilhados; somente ações ativas são aceitas |
| `janela.py`, `jogo.py` | Janela Tkinter/áudio nativo e entrada compatível com o projeto original |
| `jogo_web.py` | Ponte Python: renderiza RGBA e processa coordenadas/teclas |
| `index.html`, `estilo.css`, `main.js` | Interface, canvas, eventos, carregamento, áudio e tela cheia; sem lógica da partida |
| `arquivos.json` | Lista dos módulos Python e artes/fontes carregados no sistema virtual |
| `assets/` | Artes, fontes e assobio original (mais o marcador de música) |
| `pyodide/` | Pyodide 0.26.4, biblioteca padrão, lockfile, WASM e Pillow 10.2.0 |
| `testar.py`, `testar_web.py` | Testes originais e testes automatizados reais em Chromium |
| `.nojekyll` | Desabilita o processamento Jekyll do GitHub Pages |

Todos os caminhos são relativos. A resolução lógica é 960 × 720; o tamanho CSS ajusta o canvas ao espaço disponível sem recortes, conservando a proporção 4:3. Os pixels são enviados diretamente do Pillow ao Canvas por ImageData e não há loop de redesenho contínuo.

### Pyodide incluído localmente

A versão **0.26.4** foi fixada. A lista oficial de pacotes confirma **Pillow 10.2.0**, carregado com `loadPackage("Pillow")`. O wheel foi conferido pelo SHA-256 do lockfile oficial. Os arquivos mínimos foram obtidos de https://cdn.jsdelivr.net/pyodide/v0.26.4/full/ e são servidos a partir de `./pyodide/`; não é necessário acessar a CDN ao jogar.

Se preferir usar a CDN (menos upload, porém uma dependência externa a mais), substitua em `main.js` somente a definição de `PYODIDE_DIR` por:

```js
const PYODIDE_DIR = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
```

**A configuração testada e recomendada é a local**, já incluída. Para uma atualização futura, não misture versões de runtime, arquivos .wasm, lockfile e wheel.

Fontes oficiais:
- https://pyodide.org/en/0.26.4/usage/packages-in-pyodide.html
- https://pyodide.org/en/0.26.4/usage/downloading-and-deploying.html
- https://pyodide.org/en/0.26.4/usage/loading-packages.html

## 7. Testes e problemas comuns

Testes originais: `python testar.py`.

Para repetir os testes do navegador (opcional; não é necessário para publicar):

```bash
python -m pip install playwright Pillow
python -m playwright install chromium
python testar_web.py
```

O teste inicia o servidor HTTP numa porta local, abre o site numa subpasta, realiza as três partidas e salva 12 imagens e resultados em `evidencias-testes/`, ao lado da pasta do site. Caso já tenha um Chromium instalado, a variável de ambiente CHROMIUM_EXECUTAVEL pode apontar para o caminho do executável.

| Problema | O que fazer |
|---|---|
| Página 404 | Verifique Settings > Pages, branch main e /(root), aguarde o deploy e copie o endereço exibido. |
| Carregamento não conclui | Verifique se TODOS os arquivos de pyodide/ e assets/ foram enviados; recarregue. |
| Arquivos ausentes / erro de texto | Não altere nomes, letras maiúsculas/minúsculas nem a organização das pastas. |
| Sem som | Toque primeiro em Toque para começar, confira o volume/silencioso do aparelho e tente OUVIR ASSOBIO. A pista escrita permanece disponível. |
| Tela pequena no celular | Gire o aparelho para a posição paisagem. O formato 4:3 original é preservado. |
| Tela cheia indisponível | Use o navegador normalmente; nem todos oferecem Fullscreen API, particularmente certas versões móveis do Safari. |
| Alterações não aparecem | Aguarde o deploy terminar, recarregue a página ou limpe o cache. |
| Falha ao abrir com dois cliques | Use o servidor HTTP local ou o endereço publicado. |

Veja `RELATORIO_PORTABILIDADE.md` para o resultado dos testes realizados e as limitações conhecidas.

Licenças das fontes em `assets/LICENCA_FONTE.txt`; licenças Pyodide/CPython em `pyodide/`. O wheel do Pillow inclui a própria licença.
