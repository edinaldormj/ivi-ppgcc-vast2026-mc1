# Work 2 — Relatório de execução para o Og

**07/12/2026 · MC1 TenantThread · candidato v0.1.0.** Os quatro incrementos foram executados. O conjunto está submetido ao Og. A execução local verificou os 15 testes, as seis células de código do MVP e as quatro do notebook W1. A validação no Colab hospedado permanece pendente.

| Requisito | Produto e verificação | Resultado |
|---|---|---|
| P01 · [PR #16](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/16) | Normalização reutilizada; igualdade de 11 campos e rodada; retorno integral ao objeto primário | 912 IDs únicos, 23 contextos, 100 presenças rodada/agente, sete emissores e 77 posts públicos |
| P02 · [PR #17](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/17) | Resolver cada valor bruto no JSON e comparar o alvo visível por cenário | 912 origens em cada cenário; 749 valores preenchidos; 163 nulos; 483 IDs existentes e 266 menções provisórias |
| P03 · [PR #18](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/18) | Resolver campo, hash e versão; rejeitar órfãos, duplicatas, alteração de trecho ou fonte; conferir a projeção pública com os JSONL versionados | Duas alegações, nove registros de campo, nove vínculos e três revisões do executor |
| P04 · [PR #19](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/19) | Executar o notebook, validar Vega-Lite e resolver os cinco marcadores nos três cenários | Filtro e seleção implementados; retorno programático confirmado para cada marcador. A interação gráfica aguarda teste em navegador |

## Integridade dos insumos

A execução do verificador W0 com os quatro ZIPs reproduziu o resultado arquivado após normalização CRLF/LF. Foram 1.840 bytes na saída Windows e 1.813 na referência. Os hashes do script, da referência e dos quatro ZIPs conferiram com o manifesto. CRC íntegro no ZIP Maritaca, 31/31 hashes internos e JSON primário idêntico. Os 11 campos e a rodada das 912 mensagens coincidiram integralmente. O CSV anterior tem 575 linhas, com 575 valores vazios em time_order. O W2 usa a normalização JSON integral e lê participantes e contexto diretamente da fonte oficial.

O [perfil de campos](dados-w2.md) documenta ausências, tipos, pais e listas vazias. Há 826 estados internos nulos, 194 listas de destinatários vazias e 68 presenças com ação declarada nula. Um registro de presença é uma linha da lista de participantes daquela rodada. Nesta versão, os 100 pares de presença coincidem com os pares de autoria observados. A coincidência não torna os conceitos intercambiáveis.

## Referências e episódio demonstrativo

Os 309 alvos brutos não futuros são todos estritamente anteriores; simultâneos, zero. Cada um dos 174 alvos brutos futuros foi preservado. A troca do segmento de rodada produz 174 candidatos existentes, estritamente anteriores, do mesmo canal e com ID diferente da origem. Os 266 valores restantes conservaram o rótulo provisório de menção. A auditoria de tempo ou existência não determina a intenção discursiva.

| Cenário | Origens | Alvos por ID exibidos | Composição |
|---|---:|---:|---|
| S0 | 912 | 483 | 309 anteriores e 174 futuros brutos |
| S1 | 912 | 309 | anteriores brutos; as inversões ficam acessíveis para auditoria |
| S2 | 912 | 483 | 309 anteriores brutos e 174 candidatos explicitamente não validados |

A mediana inferior, após ordenar inversões por timestamp e ID de origem, escolheu a posição 87 de 174. A origem 20460605_17_030 ocorre às 13h29. Seu alvo bruto ocorre às 18h26 (+297 minutos), e o candidato às 13h26 (−3 minutos). O candidato tem o mesmo emissor e canal. A origem é curta e duas mensagens intervêm, o que impede atribuir com segurança a ação a um antecedente específico. C-W2-01 observa a inversão. C-W2-02 registra sustentação insuficiente para a interpretação discursiva. O Ledger preserva o indício temporal favorável, a ausência de endereçamento específico na origem como elemento contrário à atribuição e os registros contextuais.

## Reprodução, versões e integração

[Comandos local/Colab](../../data/README.md) · [notebook](../../notebooks/work2_mvp.ipynb) · [matriz](../traceability.csv) · [transição ao Og](transicao-w2-og.md).

Windows, Python 3.12.8, Pandas 2.2.2, Altair 5.0.1, Pytest 7.4.4, IPython com ipykernel 6.28.0, nbformat 5.10.4 e nbconvert 7.16.4. O ambiente disponível diferiu das versões fixadas no W1. A suíte final passou com 152 avisos de depreciação de dependências. A execução com sockets ficou bloqueada na inicialização. O executor alternativo em IPython executou as células em ordem e verificou a especificação. A conexão com o navegador para o teste hospedado foi interrompida antes de abrir o Colab.

Base main `297e0f0c2673befbcfd95a1123e73985fc143ba8`. A `cba20256d655c27ffac377a96294d63b34c4509b`. B `d7dfb96e28bab988efda56e7ddad87265e045f10`. C `e7153cfc926fd586788bf7cf998796f679b1588a`. Código D congelado `9e048cdcb14db71f14c917dbfba104023933b18c`. Notebook executado `78a8f3a398fd02456344a99801f4d0659341f76f`. Cada PR tem como base o incremento imediatamente anterior, com #16 voltada à main. As issues #1–#4 seguem disponíveis para o parecer. O identificador v0.1.0 é uma versão candidata, sem tag de aceite.

O pacote W02_resultados_restritos_v01.zip contém 11 coleções JSONL e um manifesto, com 241.982 bytes e SHA-256 `053fdd49077f2448ec9c3e851ac56c981d3e2c8a92366c32c827244a0d71c84c`. O teste regenerou o ZIP duas vezes com igualdade binária, verificou CRC, contagens e hashes internos. O checksum informado pelo Drive coincide. O GitHub contém somente a projeção permitida. Os JSONL locais/Drive preservam campos integrais.

## Leitura, participação e limites

Leitura do mandato, START_HERE, parecer e transição W1, plano, decisões, contrato do Ledger, requisitos, manifesto público, instruções de reprodução, matrizes, backlog, status e issues #1–#4. No Drive foram lidos o manifesto completo, W0-00 e W0-01, o relatório e a transição W1. O diagnóstico W0-01 contém pistas históricas; a regra de escolha do episódio não usa essas pistas. O JSON integral foi processado por código. A leitura semântica concentrou-se na origem, candidato, alvo bruto, mensagens intervenientes e contexto da rodada.

As demais 173 relações candidatas e as 309 relações anteriores não receberam julgamento semântico individual. Os relatos sobre execução histórica dos três scripts Maritaca e suas figuras foram recebidos sem nova reprodução. Não foram lidas as narrativas dos benchmarks para selecionar o episódio, os relatórios individuais externos ou o conteúdo de MC2 para investigação. Os ZIPs de decisão e MC2 entraram apenas no controle de hash. Não houve leitura integral do corpus por um revisor humano nem revisão semântica independente. O executor usou as tabelas já auditadas do Maritaca; nenhum modelo externo foi acionado ou teve acesso testado. O teste hospedado é a única intermediação operacional solicitada ao proprietário. O aceite pertence ao Og.

## Complemento de encerramento pelo Og — 09/12/2026

Preservado o relatório histórico acima. Posteriormente, em 07/12, o documento reservado de transição registrou execução das seis células em Chrome/Colab, Python 3.13.18, Pandas 2.2.3 e Altair 6.3.0, com os dois ZIPs; S0/S1/S2 exibiram 2/1/2 marcadores e a consulta R-20460605_17_027-content resolveu o campo primário /rounds/17/communications/26/content. A revisão discursiva permanece ambígua. Resultado reportado pelo executor, não reexecutado nesta integração. A pendência de validação hospedada do relatório original está sanada documentalmente; a harmonização de versões fica no W5. Aceite em [parecer](parecer-og-w2.md). A tag v0.1.0 deve identificar a revisão integrada, não o candidato isolado.
