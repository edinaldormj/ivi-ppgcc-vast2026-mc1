# Relatório do Work 1 · 06/12/2026

## Resumo executivo

Infraestrutura preparada para avaliar a investigação da quebra do embargo no MC1. O Og recebe a fundação, o plano v0.3 e os controles reproduzíveis. O Work 2 aguarda seu parecer. O relatório de execução no Drive está em Desafio-Final → Work 1 — Fundação → W01 — Relatório de execução para o Og. Essa identificação por pasta e título evita expor um link de edição na documentação pública.

## Incrementos e entregas

| Incremento | Execução | Produtos verificáveis |
|---|---|---|
| W1-A | Inventário de acessos, organização do Drive, separação entre inventário de acesso e documentação pública | README, configuração, templates GitHub e estrutura do Drive preservando W0 |
| W1-B | Consolidação dos quatro documentos de transição e verificação do formulário no ZIP | Plano e cinco diagramas, D-01–D-17, requisitos, matriz, riscos, fontes, manifesto e contrato do Ledger |
| W1-C | Ambiente Python, execução do verificador herdado, controles complementares, notebook e pacotes de colaboração | Testes, instruções, backlog, nove modelos, relatório e transição W2 |

## Testes e visibilidade

- Leitura integral dos quatro documentos 00–03 e do mandato W1. Leitura do script, de sua saída preservada e do formulário oficial no ZIP. Inventário de 11 insumos, com tamanho confrontado com o Drive e hashes locais calculados; conferência de três membros substantivos do ZIP MC1.
- Reexecução de work0_verificar.py. A saída de 1.813 bytes coincidiu byte a byte com work0_verificacao.txt. O ZIP Maritaca contém 32 arquivos; os 31 hashes internos conferem. O JSON MC1 coincide com o original e os 11 campos mapeados e a rodada das 912 mensagens apresentaram zero divergências. O CSV de arestas contém 575 linhas e omite as 174 inversões.
- Três testes Pytest sobre os 174 candidatos da base identificada por hash. Todos os candidatos precedem estritamente a origem, usam o mesmo canal e têm ID diferente do da origem. A decisão sobre cada vínculo depende de revisão semântica progressiva.
- Notebook validado e quatro células executadas em kernel Jupyter no mesmo processo. SHA-256, 23 rodadas, 912 mensagens/IDs únicos, sete emissores, 77 posts públicos e especificação Vega-Lite de seis canais conferidos. A execução pelo nbconvert com kernel separado falhou na abertura de sockets deste ambiente. Interface gráfica do Jupyter, renderização no navegador do avaliador, Colab hospedado e Windows permanecem sem teste.
- Resultados anteriores sem nova execução: três scripts internos do Maritaca, figuras exploratórias, rankings de modelos, interpretações de benchmarks e pistas causais. O W1 conferiu os hashes, mas não realizou leitura integral de livros, dissertação, relatórios individuais ou corpus textual para julgamento semântico. A consulta web às páginas oficiais VAST não retornou conteúdo; o formulário foi verificado na cópia original preservada.

## Decisões de execução

O proprietário autorizou explicitamente o repositório público para código e documentação, sem dados originais ou links de edição. Publicar um inventário por nomes e hashes, manter o mapa de URLs no Drive e apontar do Drive para o GitHub. Usar as labels existentes do repositório, dispensar NetworkX no teste de infraestrutura e adotar o kernel no mesmo processo para a verificação executável. A Wiki está habilitada; os documentos canônicos continuam em docs/.

## Reprodução, avaliação e transição

Seguir [as instruções de ambiente e dados](../../data/README.md). Conferir [estado](../status.md), [backlog](backlog.csv) e [transição](transicao-w2.md). O backlog oficial e seus números estão em GitHub Issues, com correspondência no CSV. A entrega técnica dos 14 produtos pode ser conferida no relatório do Drive. A integração por PR e a versão efetivamente publicada são verificáveis no histórico remoto. O aceite científico dos candidatos, a aceitação formal pelo Og e a decisão de iniciar W2 continuam pendentes.
