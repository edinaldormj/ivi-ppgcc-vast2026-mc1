# W3-P · revisão adversarial e transição para o Og

O notebook `notebooks/work3_investigacao.ipynb` reúne a investigação principal para revisão. As cinco branches candidatas estão empilhadas na ordem A → B → C → D → E. O Og avalia cada diferença e adjudica as divergências com o proprietário.

## Reprodução

1. Use os dois ZIPs originais com as variáveis MC1_INPUT e MC1_MARITACA conforme data/README.md. Disponibilize os pacotes W3-A_v1.zip a W3-E_v1.zip da área reservada em um diretório indicado por W3_PACKAGES.
2. Na raiz da revisão, execute `python -m pytest -q tests` e `python scripts/executar_celulas.py notebooks/work3_investigacao.ipynb`. O notebook lê somente receitas e relatórios dos pacotes. O código reconstrói os resultados quantitativos, registros, visuais e deduções a partir dos insumos verificados. Os julgamentos semânticos nas receitas identificam as escolhas do executor. A seção final exibe a trilha da alegação até o registro.
3. Para refazer somente W3-E, execute `python -m src.w3_review --recipe CAMINHO/recipe.json --prior SAIDA_W3_D --out SAIDA_W3_E`. A revisão separa premissas calculadas de julgamentos semânticos, aceitação da implicação material, aplicabilidade e conflito. As quatro coleções do Ledger integram o histórico herdado. O pacote inclui a comparação S0/S1/S2, os julgamentos semânticos sobre relações sensíveis, as deduções e o relatório.
4. O caderno de figuras é uma saída opcional em PDF para leitura offline. Pode ser refeito com Matplotlib e NumPy por `python -m src.w3_print --b SAIDA_W3_B --c SAIDA_W3_C --d SAIDA_W3_D --recipe CAMINHO/recipe.json --out Caderno_W3-P.pdf`. Os HTMLs Altair e o notebook fornecem vistas exploratórias com detalhe e filtros.

## Encaminhamento

Os quatro relatórios anteriores e o relatório consolidado ficam na área reservada W3-P. O pacote cego do W3-A contém somente questões, referências ao corpus, hashes e critérios. O julgamento da frente principal está congelado à parte. O Og conduz a comparação com julgamento independente e registra acordo, divergência, fonte e decisão do proprietário. A projeção pública preserva nos arquivos de código apenas os procedimentos de análise. O parecer científico e a autorização de W4 pertencem às instâncias previstas no protocolo.
