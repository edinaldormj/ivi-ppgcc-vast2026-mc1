# Ogf — registro preliminar do gate W5-E2 (histórico)

**Superado pelo [parecer consolidado](parecer-ogf-w5-e2.md), após recebimento do pacote.**
16/12/2026 · Ref. #11/#12 · Não constitui parecer final ou autorização de integração/W6.

## Deliberação e escopo
O proprietário declarou encerrada a produção técnica pela COL, encaminhou W5 ao gate de encerramento e determinou que refinamentos não impeditivos sejam tratados no W6. Preservar E1R-r8.1 homologada, W3-F, W4-D e v0.3.0. Não reabrir ciclos W5 por preferências editoriais. Slides definitivos: Ogf e proprietário; vídeo: proprietário.

## Evidência
- COL declarou entrega de notebook limpo e executado, HTML, mapa 11.4, relatório PDF/DOCX, folha Q1–Q3 PDF/DOCX, kit e pacote técnico; reportou 69 testes, 23 células de código executadas, 17 specs cobertas, 21 figuras e 36 capturas. Não são resultados de reexecução do Ogf.
- Ogf localizou os sete arquivos na biblioteca e leu trechos indexados do relatório e da folha formal. Q1–Q3, cenários S0–S2, denominadores, ausência de inferência causal e limites de independência estão coerentes nos trechos examinados com o mandato. A materialização dos bytes não foi autorizada pelo serviço de arquivos; não foi possível validar CRC, SHA-256, paridade, renderização integral, notebook executado ou o índice do kit. A cópia do notebook homologado foi identificada por metadados do Drive. Solicitar ao proprietário o pacote técnico bruto, e kit separado se não contido nele. Nenhum erro crítico de mérito identificado na amostra; integridade/completude não certificadas.
- As pastas W5/W5-E/W5-E1R no Drive acessível conservam produtos históricos; W6 e Entrega final vazias. Busca por nomes exatos dos produtos E2 não retornou os novos arquivos no Drive. Biblioteca não substitui depósito reservado verificável.

## Configuração
Main observada: 17e5b9dc2e9f2ce56afc1eb75de12f384c1fc1ee. PRs #45/#46 integradas. PR #42 w5/col-d (7a39caa20d7fdd20fa9e1321c17f2fe52b203f6d) aberta, não mergeável; #43 w5/col-e (0831c356cbc2b3ed71f07655f982ff6b2ae980cd) sobre #42, e #44 w5/col-e1r (030fd0d5f00a6c816e0f1e06f641436f18bba82c) sobre #43, abertas e mergeáveis nas respectivas bases. Não há branch W5-E2 identificada na consulta; #44 descreve a amostra com 66 testes, não demonstra publicação da r8.1/E2. Não integrar a cadeia como se representasse E2. Reconciliar docs/traceability.csv preservando governança; verificar projeção pública e história sem corpus, saídas ou IDs privados. Manter heads anteriores. Sem merge/release.

## Transição proposta (não autorizada)
W6-A: inventário/manifestos, abrir produtos, execução limpa e testes/interações, confronto com notebook homologado e W3/W4; registrar o que não foi executado. W6-B: correções necessárias e lapidação focalizada, onze tarefas do Atlas, legibilidade, Q1–Q3 e fontes; não simular avaliação humana. W6-C: consistência dos slides e demonstrações, limite 10 MB, vídeo 15–30 min e abertura pelo link; submissão SIGAA pelo proprietário até 20/12 às 23h59. W6-D: integração pública segura após gate e autorização, depósito reservado, parecer final e registro de limitações; release somente mediante autorização. Paralelizar apoio à apresentação; evitar nova investigação sem erro material. A01 permanece pendente; A02/P13 aguardam gate E2 e auditoria final. P05/P15 conservam exceções expressas. Critérios do evento V01–V03 condicionais à submissão. Issue #11 permanece aberta até parecer consolidado; #12 permanece sem autorização.
