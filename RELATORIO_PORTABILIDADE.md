# Relatório de portabilidade — Lendas da Amazônia

**UFRA — Sistemas de Informação (NAP 2) | 18/12/2026**

## Implementação

- Pyodide **0.26.4**, CPython 3.12.1 WebAssembly e Pillow **10.2.0** distribuídos localmente; a disponibilidade do Pillow foi confirmada na documentação oficial da versão e no lockfile. O SHA-256 do wheel é idêntico ao oficial.
- `conteudo.py`, `logica.py` e `testar.py` comparados byte a byte: exatamente iguais aos originais. As artes, fontes, licença de fonte e assobio existentes também permanecem idênticos.
- Comparação textual das definições de desenho, constantes e classe Renderizador: idênticas ao trecho original, sem alterar os pixels produzidos pelo código de desenho.
- A antiga janela foi separada em `janela.py` e os comandos comuns em `controle.py`. `jogo.py` continua sendo o ponto de entrada nativo.
- O navegador recebe imagens RGBA de Python no canvas 960 × 720. JavaScript cuida apenas de eventos, carregamento, áudio, tela cheia e exibição. O estado da partida continua exclusivamente em Python.
- Sem service worker ou PWA: não é necessário para jogar e sua ausência evita risco de versões antigas misturadas em cache. O projeto estático não inclui as 16 prévias JPEG antigas (não usadas pelo jogo).

## Testes executados e resultados

**Originais:** `python testar.py`: 5/5, OK. Antes e depois da adaptação.

**Chromium real headless 131.0.6778.33 + Playwright**, por HTTP com `python -m http.server` e URL em subpasta, como no GitHub Pages:

| Viewport | Canvas visual | Carregamento local até 100% | Resultado |
|---|---|---:|---|
| Celular paisagem 844 × 390, DPR 2 | 520 × 390 | 2,33 s | 60/120, 6 acertos, 12 respostas |
| Celular retrato 390 × 844, DPR 2 | 390 × 292,5 | 2,11 s | 60/120, 6 acertos, 12 respostas |
| Notebook 1366 × 768, DPR 1 | 1024 × 768 | 2,14 s | 60/120, 6 acertos, 12 respostas |

Nos três viewports: menu, todas as histórias e perguntas, acertos e erros, releitura com pontos e resposta preservados, duplo acionamento sem pontos duplicados, resultado e reinício zerado; nenhum erro no console, na página ou nas requisições. Foram capturadas menu, história da Matinta, feedback e resultado em cada viewport (12 PNGs), com canvas 4:3 totalmente visível. No notebook foram exercitados teclado e tela cheia.

Os 3 gatilhos de som conferidos por partida foram entrada na quarta fase, assobio na história e assobio no quiz. Um teste adicional com uma faixa OGG temporária (não incluída na entrega) confirmou música em loop a 35%, alternância com M, redução para 13% durante o assobio e restauração ao final. O evento de aba oculta está implementado; a pausa/retomada em dispositivos reais não foi medida.

**Comparação de pixels:** o PNG extraído do canvas do menu foi comparado com o mesmo Renderizador em Python nativo (Pillow 13.0.0). Em todos os viewports, **99,67506%** dos 691.200 pixels são RGB exatamente iguais; erro médio absoluto RGBA **0,25924**, em escala de 0 a 255. A diferença residual é compatível com rasterização de fontes em versões distintas de Pillow/FreeType. Nenhuma arte, composição ou conteúdo foi alterado.

A captura dos frames e os resultados JSON estão no pacote separado de evidências. O teste reproduzível está em `testar_web.py`.

## Tamanho e tempo de carregamento

O site estático ocupa aproximadamente **25 MB** sem compressão HTTP, incluindo cerca de 17 MB de runtime Pyodide/Pillow e 8 MB de assets/código. O maior arquivo tem cerca de 10 MB. As medições acima são por localhost com Chromium, não por internet pública. A 10 Mbit/s, 25 MB requerem cerca de 20 segundos só de transferência sem compressão, além da inicialização; o tempo de rede real varia com a conexão, compressão HTTP, cache e desempenho do aparelho.

## Limitações

- O pacote está pronto para publicar, mas não foi publicado em um repositório real. É necessário concluir o guia do README e testar a URL pública antes da entrega.
- Os três viewports são emulados pelo Chromium; não substituem testes em aparelhos físicos, outras engines (Safari, Firefox) ou conexões móveis. Em especial, o suporte ao áudio, à tela cheia e ao ajuste de volume pode variar por navegador.
- Por exigência do palco fixo e visual original, a leitura e os alvos de toque ficam menores no retrato. A recomendação de paisagem é mostrada em celulares e a partida continua em retrato.
- O projeto Tkinter mantém a entrada e os testes de renderização, mas a janela nativa não foi aberta neste ambiente sem display gráfico.
- A primeira abertura precisa de conexão com o servidor dos arquivos. Não há cache offline garantido, por não usar service worker. Depois de carregar, a partida ocorre localmente no navegador. Recarregar a página inicia uma nova partida, como fechar/reabrir o jogo nativo.
- O arquivo vazio `assets/musica.ogg` funciona como marcador opcional; pode ser substituído por uma música OGG válida sem alteração do código.
