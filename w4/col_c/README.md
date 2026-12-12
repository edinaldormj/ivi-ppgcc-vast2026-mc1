# W4-C · Caderno de exploração 221B

O incremento usa a pasta atlas do pacote B aceito e a árvore reservada W3-F. Trabalhe em um destino novo. Os HTML, as capturas e os conjuntos de evidências são produtos de avaliação interna. O leitor pode extrair o pacote e abrir atlas/index.html diretamente do disco.

A partir da raiz do repositório, com Python, dependências de B e Node disponíveis, execute os comandos abaixo.

```sh
python -m w4.col_c.build "$W3F_DIR" "$W4B_ATLAS" "$W4C_ATLAS"
python -m w4.col_c.check "$W3F_DIR" "$W4B_ATLAS" "$W4C_ATLAS"
python -m w4.col_c.browser_check "$W4C_ATLAS" "$W4C_CAPTURAS" --port 9250
```

O último comando usa websockets e uma aba Chromium com DevTools no endereço local indicado. O programa desativa a rede nessa aba, percorre as páginas e grava capturas PNG reais. Crie o diretório de capturas antes da execução. Para reproduzir as impressões com Slicer 5.12 e Qt WebEngine, defina W4C_ATLAS e W4C_PRINT e abra print_qt.py com a opção --python-script. A versão limpa do notebook faz o build e executa a suíte C com os mesmos três caminhos.

O estado de leitura viaja nos parâmetros periodo, agente, canal e classe. A ausência de parâmetros abre o período geral e as relações anteriores de S1. Os exemplos documentais conservam seu contexto de origem. V04 e V07 conservam as unidades das tabelas congeladas. As tabelas históricas complementares permitem verificar a abrangência original.
