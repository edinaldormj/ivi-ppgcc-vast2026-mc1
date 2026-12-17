# Work GIT — Encerramento técnico do W5

Relatório ao Ogf · 17/12/2026 · [PR #48](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/48) · [W5](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues/11) · [W6](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues/12)

## Referência pública

A tag `v0.4.0` e a antiga `main` apontavam para `17e5b9dc2e9f2ce56afc1eb75de12f384c1fc1ee`. O GitHub registrou a publicação em 17/12/2026 às 00h08min12s UTC, ainda em 16/12 às 21h08min12s em Belém. Essa versão antecede os produtos do W5.

O proprietário escolheu preservar a publicação e autorizar `v0.4.1`. Reposicionar a tag anterior deixaria cópias distintas com o mesmo identificador. A correção mantém reproduzível o histórico das duas referências.

| Objeto | SHA |
|---|---|
| Candidato em `release/v0.4.0-w5` | `20a5d6008791c7366f0b4f3503af15e841164151` |
| Merge da #48 e alvo de `v0.4.1` | [`41cb8e2c5cdeecfaabcc8051a92c73755c7e6e2b`](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/commit/41cb8e2c5cdeecfaabcc8051a92c73755c7e6e2b) |
| Árvore comum ao candidato e ao merge | `1d346c75ba7f444d054e11f5dc2a950b2d00a14c` |

A branch [release/v0.4.1-w5](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/tree/release/v0.4.1-w5) foi conferida nesse commit. Na verificação após o merge, a tag e a release corretivas ainda estavam pendentes. A confirmação posterior deve constar na [issue #11](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues/11) e no [catálogo de releases](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/releases). Usar o SHA da tabela mesmo que a documentação ou o W6 avancem na `main`.

## Integração e histórico verificados

O candidato tinha 23 commits exclusivos, zero na direção contrária e 33 arquivos de diferença. Os pais do candidato são os heads de #47 e #44, nessa ordem. O merge da #48 tem como pais a antiga `main` e o candidato. A comparação entre candidato e merge devolveu zero arquivos de diferença. O ruleset 29738180 estava ativo, com PR obrigatória e resolução de discussões. A #48 estava sem conflitos e sem discussões de revisão pendentes.

| PR | Head conferido | Tratamento |
|---|---|---|
| [#42](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/42) | `7a39caa20d7fdd20fa9e1321c17f2fe52b203f6d` | GitHub registrou integração pela #48. A consolidação preservou a rastreabilidade da #47 e superou o conflito. |
| [#43](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/43) | `0831c356cbc2b3ed71f07655f982ff6b2ae980cd` | Ancestral da integração. Encerrada com justificativa, sem merge na branch intermediária. |
| [#44](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/44) | `030fd0d5f00a6c816e0f1e06f641436f18bba82c` | Segundo pai do candidato. Encerrada com justificativa. Seis arquivos técnicos intermediários foram substituídos pela projeção E2. |
| [#47](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/47) | `bc7e32060b75e1bd0be5516788a29cbbab451a46` | Primeiro pai do candidato. Nove arquivos de governança preservados. GitHub registrou integração pela #48. |
| [#48](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/48) | `20a5d6008791c7366f0b4f3503af15e841164151` | Integrada por merge commit, sem squash ou rebase. |

Cada head apresentou zero commits exclusivos frente ao merge. As cinco branches foram preservadas. Nenhuma tag publicada, permissão ou regra foi modificada.

## Verificações do Work GIT

- Recalculados os identificadores das 24 árvores da comparação, incluindo a base. Conferidos 61 objetos de arquivo, incluindo versões intermediárias e documentação de controle. Os 24 arquivos técnicos coincidiram em conteúdo e hash Git com a projeção pública E2. Os nove de governança coincidiram com a #47.
- Seis versões de notebooks sem saídas, anexos ou contadores de execução preenchidos. Análise de sintaxe de 22 versões de arquivos Python. A busca por links privados, credenciais usuais e blocos codificados extensos não encontrou exposição. As referências locais detectadas eram verificações negativas nos testes.
- A busca textual pelas 797 comunicações com pelo menos 70 caracteres, entre as 912 do ZIP original, não encontrou transcrição integral após normalização de espaços. A verificação cobre a mudança e seu histórico, sem garantir a ausência de fragmentos curtos, paráfrases ou outras codificações.
- Com o ZIP oficial e os recursos do notebook limpo r8.1 em ambiente local reservado, foram aprovados 14 testes e três ficaram fora da seleção. O comando foi `python -m pytest tests/test_w5r.py -q -k 'publico or modo or widget or hash_e_ausencia or adulteracao or cache'`, com `W5_MC1` e `W5R_RECURSOS` definidos. O teste de adulteração valida o manifesto interno e a integridade dos recursos.

## Limites e transição

O [parecer do Ogf](parecer-ogf-w5-e2.md) registra a homologação e as verificações do pacote reservado. As 69 regressões e a execução integral registradas pela COL não foram repetidas neste trabalho. A reprodução independente e as onze perguntas de compreensão (P14) permanecem no W6-A. Os resultados científicos, o E1R-r8.1 e os produtos W3-F e W4-D foram preservados.

O proprietário autorizou o W6. A [issue #12](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues/12) acompanha revisão editorial, apresentação de até 10 MB, vídeo de 15 a 30 minutos, validação e submissão no SIGAA. A01, A02, A03 e P14 continuam pendentes. A autorização não inclui a integração de produtos do W6 nem a publicação de v1.0.0.
