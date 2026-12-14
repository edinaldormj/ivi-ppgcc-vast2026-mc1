# W4-D · Caderno 221B

O construtor aplica as correções D ao candidato C e recupera o grafo tipado do B. Os diretórios de entrada são somente leitura. Use um destino reservado novo. O leitor final abre atlas/index.html diretamente do disco.

A partir da raiz do repositório, com as dependências Python de C e Node:

```sh
python -m w4.col_d.build "$W3F_DIR" "$W4C_ATLAS" "$W4B_ATLAS" "$W4D_ATLAS" "$DEJAVU_DIR"
python -m w4.col_d.check "$W4C_ATLAS" "$W4D_ATLAS"
```

DEJAVU_DIR contém DejaVuSans.ttf e DejaVuSerif.ttf, usadas como fallback local. Inclua o copyright da distribuição DejaVu no pacote. O notebook limpo usa as mesmas cinco variáveis. O pacote de avaliação inclui as fontes embutidas no CSS e as licenças.

Para testar uma aba Chromium com DevTools local na porta 9250, crie o diretório de capturas e rode separadamente:

```sh
python -m w4.col_d.browser_check "$W4D_ATLAS" "$W4D_CAPTURAS"
python -m w4.col_d.matrix_check "$W4D_ATLAS"
```

Na execução Qt, exporte QTWEBENGINE_REMOTE_DEBUGGING=9250, W4D_ATLAS e W4D_KEY_DIR (pasta temporária exclusiva). Abra qt_host.py no Slicer com --python-script para criar a aba e receber eventos de tecla nativos Qt. Para Chromium convencional, omita W4D_KEY_DIR. O teste de navegação usa mouse via CDP e teclado nativo ou CDP. A varredura integral aciona os botões do DOM e compara membros, SVG e cabeçalho por recorte.

Os testes de C, B e A continuam disponíveis nos respectivos módulos. As impressões usam o script col_c/print_qt.py apontando W4C_ATLAS para a saída D. A interpretação normativa permanece a do W3-F. A integração dos incrementos depende do gate do Og.
