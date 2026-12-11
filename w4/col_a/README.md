# W4-A · protótipos para decisão de identidade

Execute a partir desta pasta com Python, Pandas 2.2.3 e Altair 5.5.0 do ambiente do projeto. O primeiro argumento é a pasta extraída do W3-F. O segundo é um destino privado para os HTML. O terceiro contém os runtimes locais `vega.min.js` 5.30.0 e `vega-lite.min.js` 5.20.1, também fornecidos junto das páginas entregues.

```sh
python build.py "$W3F_DIR" "$ATLAS_OUT" "$VEGA_ASSETS"
python check_gate.py "$W3F_DIR" "$ATLAS_OUT"
node render.cjs "$ATLAS_OUT" "$CAPTURAS_OUT"
```

Para comparar as identidades, execute em outro destino com `--identity parecer`. Abra V01.html a V07.html mantendo os dois scripts na mesma pasta. Cada página contém versão, hashes das fontes, escopo e dados tabulares. V05 permite alternar geral, dia e episódio. O caderno usa os mesmos componentes. As células aceitam caminhos privados por variável de ambiente.

O gerador verifica o manifesto antes de ler as tabelas. O ensaio de renderização compila as especificações e alterna o sinal de período. O relatório interno documenta a decisão pendente do Og. As vistas de referência e os limiares de regressão se referem ao pacote W3-F congelado. A estratégia de integração é derivar cada incremento da base aceita pelo Og e registrar o novo SHA a cada liberação.
