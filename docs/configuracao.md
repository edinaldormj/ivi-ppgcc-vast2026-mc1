# Gestão de configuração

Use `main` para incrementos integrados. Abra uma issue com requisito, entrada, produto e critério de aceite, crie uma branch curta (ex.: `w2/contexto`) e referencie a issue na PR. Use commits como `docs(w1): registra plano diretor` e `test(w2): verifica integridade das referências`. Revise o diff, os testes e a rastreabilidade. O Og registra seu parecer em `docs/works/`; o proprietário resolve mudanças de escopo. Uma tag identifica um conjunto de arquivos e pode anteceder o parecer.

Backlog oficial em GitHub Issues. O título identifica Work e tarefa. Usar as labels do repositório: enhancement para engenharia/design, question para investigação e documentation para revisão/entrega. Antes do merge, confirmar branch base e resultado dos testes. Registrar versões vMAJOR.MINOR.PATCH sem mover tags já publicadas.

**Fontes oficiais.** GitHub concentra código, notebooks, testes, Plano Diretor, decisões, estado, backlog, Evidence Ledger e pareceres. O Drive preserva originais, documentação W0, prompts distribuídos, relatórios originais das LLMs, bibliografia, documentos acadêmicos e entrega. As cópias derivadas identificam origem, versão e data. Convenção de intercâmbio: WXX-INC-TAREFA_Tipo_LLM_AAAAMMDD_vNN.ext.

**Acesso público aprovado pelo proprietário em 06/12/2026.** O repositório contém apenas código, documentação e metadados de integridade. Endereços de acesso ao Drive, IDs que permitam reconstruí-los e dados originais ficam no canal de colaboração do projeto. Antes de publicar, verificar arquivos e o histórico que será transferido. A licença preexistente do repositório não estabelece licença para os insumos externos.

**Verificações.** Leitura e escrita no Drive confirmadas. O conector autenticou a conta edinaldormj e passou a gravar no repositório MC1 após sua inclusão entre os repositórios selecionados. A ativação da Wiki foi confirmada. A publicação de páginas da Wiki e o acesso das outras LLMs não foram testados.

## D-58 — Proteção obrigatória da main (16/12/2026)

O proprietário implantou o ruleset [MC1 - Proteger main](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/rules/29738180), ID 29738180. O Work 1 reportou verificação independente; o Og confirmou a configuração pela leitura da API de rulesets do repositório em 16/12/2026.

| Parâmetro | Configuração vigente |
|---|---|
| Enforcement | Active |
| Referência abrangida | refs/heads/main |
| Exclusão | Bloqueada (deletion) |
| Force push / atualização não fast-forward | Bloqueado (non_fast_forward) |
| Pull request | Obrigatória |
| Aprovações mínimas | 0 |
| Resolução de discussões de revisão | Obrigatória |
| Métodos permitidos pelo ruleset | Merge, Squash e Rebase |
| Bypass | Nenhum |
| Checks automatizados exigidos pelo ruleset | Nenhum |

A API também informa `require_extra_approval_for_unattributed_changes: true` nos parâmetros da regra de PR; não houve teste específico de seu comportamento. Não confundir zero aprovações exigidas pelo GitHub com dispensa de revisão: a opção decorre da utilização da mesma conta por diferentes chats. A revisão técnica, os testes aplicáveis, o parecer do Og e as autorizações do proprietário conforme os gates continuam obrigatórios. A ausência de checks obrigatórios na plataforma não dispensa registrar e examinar os resultados dos testes.

### Fluxo obrigatório para toda alteração destinada à main

1. Identificar a tarefa, issue ou decisão autorizadora; conferir o SHA atual da base e os limites do escopo.
2. Criar ou utilizar branch de trabalho identificada, preservar as versões candidatas e registrar commits rastreáveis. Toda alteração, inclusive exclusivamente documental, deve chegar à main por PR; vedadas gravações diretas, force push e exclusão da main.
3. Abrir PR com base e head explícitos, motivação, arquivos, evidências, resultados dos testes e limitações. Em PRs encadeadas, manter a precedência e conferir a base efetiva; não integrar na main antes do gate pertinente.
4. Revisar o diff e a procedência de dados, conferir requisitos, testes, conflitos, alterações supervenientes e discussões de revisão. Resolver discussões após tratamento efetivo, não apenas para liberar o merge. Documentar parecer e autorização aplicáveis, ainda que o GitHub não exija aprovação formal de outra conta.
5. Integrar somente pela PR autorizada, após confirmar head, base, estado de merge e ausência de discussão pendente. Se a base avançar ou houver conflito, reconciliar em branch de trabalho, preservar os registros vigentes, reaplicar verificações e obter revisão do candidato atualizado. Não sobrescrever documentação de governança nem reescrever versões congeladas.
6. Conferir o commit/árvore resultante na main, atualizar rastreabilidade, issues, estado e histórico por PR quando necessário. Releases e tags seguem autorização específica e convenções existentes; não mover tags publicadas.

Se uma gravação direta for recusada, tratar a recusa como comportamento esperado da proteção, não como defeito do conector. Não desativar o ruleset, criar bypass, alterar permissões ou contornar a regra; se uma PR legítima for bloqueada, registrar o impedimento e submeter a situação ao proprietário. Não realizar testes destrutivos contra a main.

### Impacto nas integrações em curso

Inspeção em 16/12/2026, antes da atualização D-58: PR #42 (base main) apresentou conflito (`dirty`); desde a base anterior, o único arquivo em comum com o diff documental da main é `docs/traceability.csv`. PRs #43 (base w5/col-d) e #44 (base w5/col-e) estavam `clean`; nenhuma das três apresentava discussão de revisão pendente. O conflito decorre da evolução das branches, não constitui evidência de falha do ruleset. Antes do gate E2, conferir novamente a cadeia, reconciliar a rastreabilidade sem perder D-55–D-58 e testar a projeção pública. Preservar os heads históricos e não integrar as PRs técnicas nesta atualização. W5-E2 permanece autorizado; W6 aguarda autorização. Nenhuma alteração de regras ou permissões é necessária.

## Referência do W5 após a PR #48 (17/12/2026)

A tag `v0.4.0` aponta para a base anterior ao W5. O proprietário autorizou a versão corretiva `v0.4.1` sobre [41cb8e2c](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/commit/41cb8e2c5cdeecfaabcc8051a92c73755c7e6e2b), commit da [PR #48](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/pull/48). A branch `release/v0.4.1-w5` foi criada nesse ponto para separar a base do W5 de atualizações posteriores da `main`. Preservar essa branch e as cinco branches históricas. O [relatório de configuração](works/relatorio-git-w5.md) documenta a reconciliação de #42–#44 e #47.

Antes de publicar, comparar o alvo com o SHA completo do merge e a árvore homologada. Depois da publicação, resolver a tag até o commit, comparar a árvore e conferir o estado público da release. Registrar o resultado na [issue #11](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/issues/11). Uma branch ou uma autorização isolada não comprova publicação.

## Candidata W6-N2 · 18/12/2026

A publicação corretiva descrita acima foi verificada em v0.4.1. A branch `w6/n2-integracao-r8-2` parte de `3825c7c98e24af6f1d76197a339dbfef0d58c8c5`. O [guia](works/w6-n2.md) identifica a fonte, os limites da projeção e os testes. O [manifesto](works/w6-n2.sha256) cobre os arquivos da proposta exceto a própria lista. Compare também a árvore e o histórico de commits da PR antes da deliberação.

Conferir novamente base, head, conflitos, discussões e verificações conforme D-58. D-60 e a referência r8.1 continuam vigentes. A candidata não altera tags. A revisão para v1.0.0 exige decisão posterior, validação final e inventário autorizado para publicação.
