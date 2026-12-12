# W4-B · Atlas 221B

A raiz do repositório contém a pasta w4. Execute a partir da raiz com as dependências do projeto, Pillow e Node. Os três primeiros caminhos são diretórios. A referência é o arquivo WebP da decisão D-51. Mantenha o destino dos dados e das figuras na área reservada.

```sh
python -m w4.col_b.dossier "$W3F_DIR" "$W4B_OUT" "$VEGA_ASSETS" "$W4B_BOARD"
node w4/col_b/render.cjs "$W4B_OUT" "$W4B_CAPTURAS"
python -m w4.col_b.check "$W3F_DIR" "$W4B_OUT" "$W4B_CAPTURAS"
```

O diretório VEGA_ASSETS contém as distribuições locais vega.min.js 5.30.0 e vega-lite.min.js 5.20.1. Elas acompanham os HTML entregues. O gerador verifica os hashes do manifesto W3-F e da prancha. Abra index.html após extrair o pacote e mantenha na mesma pasta os scripts, as imagens e as páginas. O notebook chama o mesmo build, renderiza os SVG e apresenta as sete famílias e as três sínteses. As células limpas requerem as mesmas cinco variáveis acima, com caminhos válidos. O diretório de saídas privadas deve ser diferente do código-fonte.

identity.py define o terceiro tema a partir de Caderno, inclui os tokens de apresentação e gera a capa. metrics.py preserva denominadores, aliases e origens. views.py reúne os componentes herdados e as extensões B. dossier.py usa as vistas também nas sínteses Q1–Q3 e registra fontes e versões por página e figura. O pacote privado contém matriz, manifesto, logs e capturas. A avaliação e integração pertencem ao Og.

O build pré-compila Vega-Lite com Node. O navegador carrega somente o runtime Vega e recupera os datasets do mesmo HTML, inclusive em leitores com JavaScript anterior ao operador de atribuição nula.
