# Comece aqui · MC1 TenantThread

## O acordo de HarborCrest · 19/12/2026

Para reproduzir a projeção pública simplificada da E1R-r8.2, siga o [guia W6-N2](works/w6-n2.md) e selecione o ZIP oficial uma vez no [notebook público](../notebooks/W6N_E1R_r8_2.ipynb). O notebook acadêmico integral permanece reservado. O Ogf aceitou a revisão 4 do W6-B4 e liberou o W6-C para produzir a apresentação. A PR #51 recebeu aceite técnico com ressalvas documentais não impeditivas e aguarda autorização expressa do proprietário para o merge. O ensaio no ambiente de gravação continua necessário. Consulte o [estado das frentes](status.md).

**Referência histórica de 17/12/2026** — Produção técnica W5-E2 encerrada com ressalvas não impeditivas. W6 autorizado pelo proprietário. A tag `v0.4.0` aponta para a base anterior ao W5. A versão corretiva [`v0.4.1`](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/releases/tag/v0.4.1) foi publicada em 17/12/2026 e conferida no commit [41cb8e2c](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/commit/41cb8e2c5cdeecfaabcc8051a92c73755c7e6e2b), resultado da [PR #48](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/48). Consulte o [relatório de configuração](works/relatorio-git-w5.md) antes de selecionar a base de trabalho.

O [plano W6](works/plano-w6.md) e a [issue #12](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues/12) orientam as próximas atividades. No marco de 17/12 ainda estavam pendentes a auditoria de reprodução, os slides, o vídeo e a submissão no SIGAA. D-58 continua em vigor. Os registros anteriores refletem a situação em cada data.

**Estado anterior (16/12/2026):** [Plano Diretor v0.5 com adendos D-55–D-58](plan.md), base técnica v0.3.0 e notebook E1R-r8.1 homologado. W5-E2 autorizado; W6 não autorizado. [Parecer de homologação](works/parecer-og-w5-e1r.md). Os registros datados abaixo são históricos; prevalece a decisão mais recente.

**Histórico de mobilização:** Plano Diretor v0.5 e base técnica W2. Consulte o [estado](status.md) e o [relatório público](works/relatorio-w1.md) antes de executar uma tarefa. O Og coordena e avalia cada incremento. W1 foi [aceito com ressalvas](works/parecer-og-w1.md); o [prompt W2](works/prompt-w2.md) está disponível, execução autorizada pelo proprietário em 07/12/2026; W2 aceito com ressalvas não impeditivas e encerrado em 09/12/2026. Consulte [parecer](works/parecer-og-w2.md), [relatório](works/relatorio-w2.md), [transição](works/transicao-w2-og.md) e [MVP](../notebooks/work2_mvp.ipynb). Tag v0.1.0 publicada e verificada. D-18–D-33 aprovadas em 08/12; leia [metodologia W3](methodology-w3.md), [Atlas](atlas.md) e [diretrizes W3–W6](works/diretrizes-w3-w6.md). W3 autorizado em 09/12/2026: [mandato W3-P](works/prompt-w3-p.md), [mandato W3-COL](works/prompt-w3-col.md), [protocolo colaborativo](works/colaboracao-w3.md). W4–W6 ainda não autorizados.

1. Leia o [plano](plan.md), as [decisões](decisions.md) e o [requisito](requirements.csv) associado à sua [issue](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues).
2. Identifique o insumo pelo [manifesto de integridade](../data/manifest.json). No Drive já compartilhado com a equipe, abra **Desafio-Final → Work 1 — Fundação → W01_Manifesto_de_insumos_v01.json** para obter os endereços dos originais. O índice do Drive também aponta para esta página.
3. Siga a [reprodução do ambiente](../data/README.md). Receba do Og um [pacote versionado](templates.md) com objetivo, entradas, cenários, limites e aceite. O pacote de investigação independente exclui as narrativas dos benchmarks.
4. Use o [contrato do Evidence Ledger](evidence.md), a [rastreabilidade](traceability.csv) e a [revisão por PR](configuracao.md). O [documento de transição](works/transicao-w2.md) identifica as dependências para W2.

## Conhecimento herdado

No Drive, abra **Work 0 — Seleção e transferência de conhecimento**. Leia 00 para orientação geral, 01 para o diagnóstico dos dados e limites dos artefatos, 02 para o histórico de escolha e 03 para a validação e as referências de design, 04 para investigação quantitativa e validação lógica. As revisões originais e os links constam do manifesto de acesso. As respostas de terceiros são reservadas à revisão metodológica.

## Navegação dos colaboradores

O guia do Drive chama-se **LEIA PRIMEIRO — MC1 | Guia de colaboração**, na pasta **Og — Organização geral**. A [Wiki](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/wiki) está habilitada como ponto de navegação complementar. As versões oficiais do plano, das decisões e dos pareceres ficam nesta árvore Git.

**Revisão multi-LLM:** [D-34–D-42](decisions.md), [protocolo/RACI](works/revisao-multillm-w3.md), [mandatos externos](works/externos/README.md). Revisores externos não devem abrir toda esta árvore; receber apenas o próprio pacote para preservar independência. W3 ainda sem aceite; W4–W6 não autorizados.

**Estado vigente D-43 (10/12):** W3 em revisão complementar limitada. Candidato W3-F congelado; [protocolo complementar](works/revisao-complementar-w3.md). Não integrar as PRs técnicas nem iniciar W4–W6. Revisores externos recebem somente seus anexos e prompts da fase autorizada, sem acesso à árvore do projeto.

**Estado vigente D-44–D-50:** W3 encerrado e integrado pela PR #30, com ressalvas autorizadas. [Parecer final W3](works/parecer-og-w3.md) · [Plano e mobilização W4](works/plano-w4.md). W4 autorizado após integração verificada; W5/W6 não. Base técnica f1501dd89f7f7353769f16204879992a8be1d8f0. [Release v0.2.0](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/releases/tag/v0.2.0) publicada e verificada.

**Ajuste operacional W4:** W4-COL assume execução principal A–D por solicitação do proprietário; W4-P apenas transferência de trabalho existente e auditoria eventual. Consultar [plano W4 atualizado](works/plano-w4.md) e adendos v2 nas respectivas áreas internas. Sem alteração da base v0.2.0.

**D-51 (11/12):** W4-A integrado; W4-B autorizado com [identidade 221B](works/identidade-221b.md). Consultar adendo específico na área W4-COL. 221B é enquadramento fictício, não entidade observada. W3 e v0.2.0 preservados.

## Gate final W4 — 13/12/2026

W4 A–D aceito tecnicamente com ressalvas não impeditivas. D candidato `f3cdfd41e584a98c221a408ecce549c47f848fb2`, PR #39 integrada em C (`38e9717542577f5aeff63aa3a92249d1ca279ed6`), PR #38 integrada na main (`27beb0a6cdab6feb83deadfab0682b6e4150e3b5`). Og verificou 32/32 blobs A–D na main. [Parecer final W4](works/parecer-og-w4.md). W3-F e v0.2.0 preservados. Proposta de release v0.3.0 e início W5 submetidos ao proprietário; W6 não autorizado.

## D-52–D-54 — Aceite W4, publicação e autorização W5 (13/12/2026)

Proprietário aceitou W4 com ressalvas do parecer, publicou v0.3.0 e autorizou W5. Og verificou tag no commit `d4e5bee44c5b802e8d28ee739279629fc7e6ff48`, release definitiva em 13/12 às 22:23:49 (UTC−03; 14/12 01:23:49 UTC). W5-COL assume execução técnica A–D; proprietário produzirá o vídeo, A01 pendente, sem produção audiovisual nesta mobilização. W6 não autorizado. Escopo acadêmico, W3-F e W4 preservados. [Mandato W5-COL](works/prompt-w5-col.md).

## D-55–D-57 — Homologação E1R-r8.1 (16/12/2026)

Em 16/12/2026, o proprietário aceitou expressamente a revisão E1R-r8.1 e o Og homologou o notebook como referência editorial e investigativa definitiva. E2 autorizado para consolidação, não encerramento do W5. [Parecer de homologação](works/parecer-og-w5-e1r.md). Slides finais: Og e proprietário; vídeo: proprietário. W6, integração técnica e nova release aguardam deliberação específica. W3-F, W4-D e v0.3.0 preservados.

## D-58 — Regra operacional vigente para todos os Works (16/12/2026)

A main está protegida pelo [ruleset ativo MC1 - Proteger main](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/rules/29738180). Antes de qualquer alteração, leia [gestão de configuração](configuracao.md) e [decisões](decisions.md). Trabalhe em branch própria e submeta PR, inclusive para documentação; não grave diretamente na main, não use force push, não exclua a branch e não crie bypass. Zero aprovações mínimas e ausência de checks obrigatórios no GitHub não dispensam revisão, testes, parecer e autorização. Toda tarefa deve registrar versão candidata, evidências, limites e estado de integração. Se houver conflito ou rejeição, trate-o no fluxo de PR e reporte ao Og; não contorne a proteção. W5-E2 continua no escopo autorizado e W6 aguarda deliberação.

## D-59 — Gate E2 (16/12/2026)

Ogf emitiu parecer favorável ao encerramento da produção técnica W5. Pacote reservado verificado e depositado; r8.1, W3-F/W4-D e v0.3.0 preservados. Consultar [parecer](works/parecer-ogf-w5-e2.md) e [proposta W6](works/plano-w6.md). W6 aguarda autorização. Slides e vídeo acadêmicos ainda pendentes.
