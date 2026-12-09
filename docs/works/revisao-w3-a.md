# W3-A · entrega ao Og

A branch inclui o Ledger generalizado, as consultas por unidade e janela, a preparação das relações por cenário, os geradores do Atlas e o notebook com saídas limpas. Refs #5, #6, #7 e #8. A base técnica corresponde à tag v0.1.0. Os resultados, parâmetros empíricos e julgamentos ficam em Work 3 — Investigação / W3-P.

Use os dois arquivos ZIP e o procedimento de ambiente descrito em data/README.md. Extraia o pacote reservado. Na raiz do repositório, indique os ZIPs com MC1_INPUT e MC1_MARITACA e copie recipe_A.json para outputs/recipe_A.json ou configure W3_RECIPE para o notebook.

```bash
python -m pytest -q tests
python -m src.w3_a --recipe outputs/recipe_A.json --out outputs/W3-A
python scripts/executar_celulas.py notebooks/work3_a.ipynb
```

Os registros primários identificam unidade, chave, campo, ponteiro e hash. Uma célula derivada guarda tabela, regra, filtros, fórmula, cenário, denominador e hashes das listas ordenadas de ponteiros do numerador e do denominador. A função count_cell recupera essas listas. O manifesto identifica a versão do código por SHA-256. Para inspecionar uma alegação, localize seu ID em ledger_links, abra o registro e execute a consulta ou resolva o ponteiro no membro identificado. A projeção por lista de campos é validada contra a coleção integral.

No notebook, V01 apresenta os vínculos de domínio e a fonte de cada relação. V02 mostra os campos e seus denominadores. V04 permite escolher uma variável e alternar contagem/proporção na visão geral e no detalhe horário. V06_relacoes conserva uma linha por destinatário ou origem/cenário. A coluna status distingue classes de relação. O peso de cada grupo em V06_pesos corresponde à contagem de registros naquela classe. Menções textuais sem alvo resolvido ficam identificadas no campo bruto. ALL conserva a identidade coletiva. Uma categoria ausente entre combinações observadas exige consultar o universo aplicável antes de atribuir zero.

Os HTMLs reservados usam as bibliotecas JavaScript referenciadas pelo exportador Altair. Os testes verificam a especificação, os campos originais, a contagem e o denominador, a integridade referencial e a projeção. A avaliação do Og e a revisão independente da amostra têm registros próprios.
