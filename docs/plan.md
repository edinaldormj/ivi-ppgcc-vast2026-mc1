# Plano Diretor v0.5

**VAST Challenge 2026 · MC1 TenantThread | IVI · PPGCC/UFPA**

## Objetivo e recorte

Explicar, por análise visual reproduzível, como uma publicação ultrapassou os controles de embargo. A conclusão sobre conduta deliberada, falha sistêmica, combinação de fatores ou insuficiência de evidências permanece aberta. O Retention Optimizer contextualiza a crise. O corpus empírico consiste nas comunicações, participantes e contexto ambiental das 23 rodadas.

A unidade de coordenação é o Work. Uma tarefa resolve uma parte delimitada; uma iteração é o ciclo de execução e revisão; o incremento é seu produto utilizável. O marco corresponde ao aceite ou a uma entrega identificada por versão.

## Produtos e precedência

Enunciado definitivo do TP4: entrega obrigatória de apresentação de slides (arquivo de até 10 MB no SIGAA) e link de vídeo de 15–30 minutos, até 20/12/2026 às 23h59. Slides incluem tecnologias, metodologia, pré-processamento, respostas Q1–Q3 e capturas contextualizadas das visualizações; vídeo demonstra estratégias, respostas e interatividade. Notebook Colab/Jupyter, relatório e folha de respostas são produtos de apoio e reprodução; kit visual subsidia slides. Rubrica com pesos não informada. Aplicação web própria é opcional. As condições do formulário do evento têm trilha separada na [matriz de requisitos](requirements.csv).

## Plano por Work

| Work | Objetivo | Entrada e dependência | Atividades e entregáveis | Responsável | Prioridade | Critério de aceite |
|---|---|---|---|---|---|---|
| W0 | Selecionar desafio e transferir conhecimento | ZIPs e análises anteriores | Documentos 00–04 e auditoria histórica no Drive | Proprietário + W0 | Concluído | Documentos e originais identificáveis |
| W1 | Habilitar colaboração reproduzível | Transição W0, mandato v0.3 | A: Git/Drive. B: plano, matrizes e contratos. C: ambiente, teste, backlog e transição | ChatGPT Work 1 + Og | Prioridade imediata | Reproduzir auditoria, conferir E01–E14 e registrar exceções |
| W2 | Entregar primeira fatia executável | Aceite W1, manifesto, JSON e normalização auditada | Integrar contexto e participantes; reconstruir relações com origem preservada; ligar um registro a uma alegação revisável e uma vista | ChatGPT Works; Claude previsto, não acionado em W2 (aceite preservado) | Crítico | Do original à vista e de volta ao ID; testes de contagem, cenário e integridade |
| W3 | Responder às três questões | MVP W2, registros, cenários e rubrica | A: Ledger generalizado e exploração transversal; B: Q1; C: Q2; D: Q3; E: revisão adversarial. Produzir Atlas exploratório V01–V07, expectativas, resíduos e validação lógica | W3-P + W3-COL; Gemini Pro principal externo; Claude, Grok e DeepSeek em tarefas delimitadas | Crítico, em paralelo a W4 | Q1–Q3, contagens e O/E/r reproduzíveis, deduções revisadas, evidências e impacto S0–S2; Atlas exploratório |
| W4 | Testar o desenho visual e a explicitação da incerteza | MVP W2 e amostras rastreáveis de W3 | A: Atlas/identidade; B: vistas estatísticas/investigativas; C: interatividade/coordenação/incerteza; D: avaliação e ensaio opcional | ChatGPT Works; Kimi em design | Paralelo após MVP | V01–V07 executáveis quando empíricas, filtros/legendas, recuperar registro, distinguir hipótese/observação e explicar divergências; documentar limites do ensaio, se realizado |
| W5 | Integrar argumentos e produtos acadêmicos | Resultados W3 + W4 revisados | Integrar notebook narrativo, Atlas anterior à estatística, relatório, respostas e kit visual; slides e vídeo obrigatórios | W5-COL: produtos técnicos; Og + proprietário: slides; proprietário: vídeo | Crítico após as duas frentes | Q1–Q3 cobertas; referências cruzadas resolvem; versão candidata ao aceite |
| W6 | Verificar reprodução e preparar entrega | Versão candidata W5 e critérios acadêmicos vigentes | Reexecutar notebook, conferir afirmações, cenários, créditos, vídeo e abertura dos arquivos; avaliar onze tarefas de compreensão/exploração | Revisor independente + Og; proprietário entrega | Crítico; contingência ao final | Parecer, limites, artefatos acessíveis e concordância do proprietário antes da entrega |

## Integração e dimensionamento

Usar uma issue por resultado testável, uma branch curta e revisão por PR. O executor identifica versão dos insumos, teste e risco residual. O Og registra aceite, ressalva ou devolução e atualiza o estado. O proprietário decide ampliação de escopo. Durante W3/W4, revisar conjuntamente as vistas quando o comportamento de uma hipótese depender do cenário. A evidência poderá exigir retorno ao W2.

Estimativa inicial de esforço relativo: W1 médio, W2 e W3 altos, W4 médio com extensão experimental ajustável, W5 médio e W6 médio. Horas humanas disponíveis ainda não confirmadas. Priorizar o percurso completo pelas três perguntas. Se a reserva diminuir, reduzir a sofisticação visual e manter reprodução e revisão. Riscos e medidas por frente estão em [risks.md](risks.md).

## A · Desenvolvimento por incrementos

A integração e o aceite da solução mínima, com autorização específica do proprietário, habilitam duas frentes. Divergências entre o desenho e os dados retornam à investigação.

```mermaid
flowchart TD
W0[Transição W0] --> W1[Fundação W1]
W1 --> G[Aceite do Og]
G --> W2[Solução mínima W2]
W2 --> W3[W3: Ledger, exploração, Q1-Q3, revisão]
W2 --> W4[W4: Atlas, design e incerteza]
W3 -->|Dados e evidências estáveis| W4
W4 -->|Ajustes e lacunas| W3
W3 --> W5[Consolidação W5]
W4 --> W5
W5 --> W6[Auditoria W6]
```

## B · Ciclo de uma iteração

Cada ciclo começa com uma questão delimitada e termina com um incremento passível de revisão.

```mermaid
flowchart TD
I[Issue e critério] --> P[Produzir incremento]
P --> T[Testar e registrar limites]
T --> R{Og aceita?}
R -->|Ajustar| P
R -->|Aceitar| M[Integrar e atualizar estado]
M --> I
```

## C · Colaboração

O Og entrega a cada executor apenas os insumos da tarefa. O revisor recebe evidências primárias e registra discordâncias antes de consultar opiniões alheias.

```mermaid
flowchart TD
D[Drive e originais] --> O[Og e pacote versionado]
G[GitHub e backlog] --> O
O --> E[Executor da tarefa]
O --> R[Revisor independente]
E --> A[Og avalia divergências]
R --> A
A --> G
A -->|Escopo ou impasse| P[Proprietário]
```

## D · Dos registros às conclusões

Cada conclusão poderá ser percorrida no sentido inverso até o texto e o campo do JSON de origem.

```mermaid
flowchart TD
B[JSON e manifesto] --> R[Registros com ID]
R --> S[Cenários S0 S1 S2]
R --> L[Vínculos de evidência]
S --> L
L --> H[Alegações e alternativas]
H --> V[Revisão e sustentação]
V --> F[Figuras e respostas]
V -->|Reexaminar| L
```

## E · Dependências e caminho crítico

Meta interna em 18/12. Dias 19 e 20 reservados à contingência. Entre W2 e W5, a frente que terminar por último determina a conclusão da etapa.

```mermaid
flowchart TD
A[W1 e aceite] --> B[W2 integrado e MVP]
B --> C[W3: exploração, Q1-Q3 e revisão]
B --> D[W4: Atlas e design essencial]
C --> E[W5 e consolidação]
D --> E
E --> F[W6 e auditoria]
F --> I[Meta 18 dez]
I --> J[Entrega até 20 dez]
```

## Esclarecimento do Og — 06/12/2026

Conforme D-16, o experimento comparativo pode ser reduzido ou dispensado se ameaçar a entrega; a comunicação explícita da incerteza e a rastreabilidade permanecem essenciais. A cópia PDF de 06/12 é histórica; este Markdown contém a orientação vigente. Ver [parecer W1](works/parecer-og-w1.md).

## Adendos aprovados em 08/12/2026 — D-18–D-33

[Metodologia W3](methodology-w3.md): exploração transversal, duas expectativas, resíduos de Pearson, lógica proposicional/trivalente, deôntica condicional, Ledger generalizado e cinco incrementos. [Atlas do MC1](atlas.md): sete famílias fundamentais, geração por código, arquitetura narrativa e critérios de compreensão. [Diretrizes W3–W6](works/diretrizes-w3-w6.md) complementam os futuros prompts; não são autorização. Ordem narrativa não replica ordem operacional. Preservar núcleo P0, simplificar extensão P1/P2 se necessário; meta 18/12, entrega 20/12 e reserva 19–20 mantidas. Estimativas adicionais 3–5 h quantitativa e 8–13 h Atlas com sobreposição, não medidas; não somar automaticamente. W2 não modificado nem integrado por este adendo. PDF v0.3 histórico.

## F · Progressão narrativa

```mermaid
flowchart TD
A[Conhecer: contexto e Atlas] --> B[Compreender: comportamento típico]
B --> C[Descobrir: estatística e hipóteses]
C --> D[Investigar e validar: Q1-Q3, lógica e incerteza]
D --> E[Concluir: resultados e limites]
```

## Condições de saída

Ao encerrar cada incremento, registrar o requisito, o produto localizado, os testes realizados, o estado das alegações e a versão de integração. Entrega acadêmica prevista até 20/12/2026. As datas intermediárias cedem aos critérios de aceite. [Decisões D-01 a D-58](decisions.md) · [Estado corrente](status.md)

## Revisão aprovada em 09/12/2026 — D-34–D-42

[Protocolo e RACI revisados](works/revisao-multillm-w3.md) e [mandatos individuais](works/externos/README.md) vinculam W3. O proprietário é A em planejamento/adjudicação. R1 investigação independente (Gemini Pro Q1–Q3 e W3-COL ampliado); R2 auditorias especializadas (Claude, Grok, DeepSeek); R3 confrontação, correção seletiva e adjudicação. Revisão externa verificável antes de aceitar W3; exceções só por aprovação. Preservar produtos congelados; não reabrir W2, não iniciar W4. Ciclo indução–abdução–dedução–confrontação. Público jurídico CivicLoom; seis atos como camada editorial, mantendo sete objetivos cognitivos e doze capítulos; [Atlas](atlas.md). Cronograma e P0–P2 preservados.

## Deliberações D-43–D-50 — 10/12/2026

D-43 revisão limitada encerrada; D-44–D-50 aprovaram ressalvas, preservação W3-F, integração e mobilização W4. [Parecer final W3](works/parecer-og-w3.md) e [plano W4](works/plano-w4.md) complementam v0.5; objetivos, critérios P0, cronograma e precedências mantidos. W3 integrado PR #30; W4 autorizado, W5/W6 aguardam decisão. Release v0.2.0 publicada pelo proprietário e verificada pelo Og.

## Redistribuição operacional W4 — 10/12/2026

Por solicitação do proprietário, W4-COL assume execução técnica integral; W4-P não duplica a implementação. Og mantém coordenação e aceite. Ver [plano W4](works/plano-w4.md), adendos v2 internos. Escopo, critérios, quatro incrementos e cronograma preservados; W5/W6 aguardam autorização específica.

## D-51 — Identidade editorial (11/12/2026)

[Identidade 221B](works/identidade-221b.md) aprovada; adoção incremental a partir de W4-B. Mantidos os objetivos, critérios, arquitetura e quatro incrementos. W4-A aceito e integrado (#34). W5/W6 não autorizados.

## D-52–D-54 — Aceite W4, publicação e autorização W5 (13/12/2026)

Proprietário aceitou W4 com ressalvas do parecer, publicou v0.3.0 e autorizou W5. Og verificou tag no commit `d4e5bee44c5b802e8d28ee739279629fc7e6ff48`, release definitiva em 13/12 às 22:23:49 (UTC−03; 14/12 01:23:49 UTC). W5-COL assume execução técnica A–D; proprietário produzirá o vídeo, A01 pendente, sem produção audiovisual nesta mobilização. W6 não autorizado. Escopo acadêmico, W3-F e W4 preservados. [Mandato W5-COL](works/prompt-w5-col.md).

## Adendo D-55–D-57 — 16/12/2026

Em 16/12/2026, o proprietário aceitou expressamente a revisão E1R-r8.1 e o Og homologou o notebook como referência editorial e investigativa definitiva. E2 autorizado para consolidação, não encerramento do W5. [Parecer de homologação](works/parecer-og-w5-e1r.md). Slides finais: Og e proprietário; vídeo: proprietário. W6, integração técnica e nova release aguardam deliberação específica. W3-F, W4-D e v0.3.0 preservados.

O mandato integral v4, depositado no acervo interno W5-E1R, rege E2. Preservar a narrativa homologada, doze capítulos, cobertura visual do conjunto notebook/Atlas/kit e resultados W3-F. E2 consolida relatório PDF/editável, folha formal Q1–Q3, kit visual atualizado e pacote com notebook limpo/executado reservado, HTML, mapa argumentativo, código, testes e manifestos. A01 permanece pendente. Não antecipar W6, integração técnica ou publicação. Esta atualização documental não altera a versão da release.

## Adendo D-58 — Gestão de configuração (16/12/2026)

O proprietário implantou a proteção da main, [ruleset 29738180](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/rules/29738180). Toda alteração destinada à main, inclusive documental, será integrada por branch de trabalho e PR, com revisão, testes aplicáveis, rastreabilidade, resolução efetiva de discussões e autorização conforme os gates. Os mandatos atuais e futuros devem observar [gestão de configuração](configuracao.md) e [D-58](decisions.md). Não há bypass; não alterar regras ou permissões sem autorização expressa. D-58 complementa o ciclo iterativo-incremental sem alterar o escopo, as entregas, os aceites existentes ou o prazo. W5-E2 permanece em consolidação e W6 aguarda autorização.

## Adendo D-59 — Transição de produção para auditoria (16/12/2026)

O proprietário encerrou a produção técnica COL e encaminhou W5 ao gate do Ogf, reservando lapidação não impeditiva para W6. A proposta de W6 inclui verificação independente, refinamento focalizado, conferência da entrega acadêmica e gestão de configuração; depende de autorização. Não reabrir W3/W4 ou alterar E1R-r8.1 sem erro relevante. Priorizar apresentação e vídeo. [Registro e proposta](works/parecer-ogf-w5-preliminar.md).

### Gate E2 — proposta de transição Ogf (16/12/2026)

Produção técnica W5 aceita em [parecer consolidado](works/parecer-ogf-w5-e2.md), com lapidação não impeditiva reservada ao W6. [Proposta W6-A–D](works/plano-w6.md): auditoria focalizada; lapidação; validação acadêmica; gestão de configuração/encerramento. Apresentação e vídeo constituem caminho crítico. W6 aguarda deliberação; não implica integração técnica nem release.

## Atualização de 17/12/2026 — D-60

Produção técnica W5-E2 encerrada com ressalvas não impeditivas. W6 autorizado pelo proprietário. A base de transição é [41cb8e2c](https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/commit/41cb8e2c5cdeecfaabcc8051a92c73755c7e6e2b). Ver [relatório de configuração](works/relatorio-git-w5.md). O [plano W6](works/plano-w6.md) incorpora a orientação editorial do proprietário. W6-A audita a reprodução e a compreensão. W6-B revisa primeiro as respostas Q1–Q3 e depois o relatório. W6-C prepara a apresentação e o roteiro com o proprietário, responsável pela gravação, publicação do vídeo e submissão. W6-D verifica a configuração e o encerramento. Continuam pendentes a auditoria de reprodução, os slides, o vídeo e a submissão no SIGAA.

## Acompanhamento em 19/12/2026 · W6

O [plano operacional](works/plano-w6.md) distingue a auditoria W6-A já aceita com ressalvas da validação em ambiente de gravação. O Ogf aceitou a revisão 4 do W6-B4 e liberou o W6-C para produzir slides e roteiro. A PR #51 da [projeção pública simplificada da r8.2](works/w6-n2.md) recebeu aceite técnico do Ogf com ressalvas documentais não impeditivas. A integração depende de autorização expressa do proprietário. Conferir a entrega acadêmica antes de tratar do encerramento e da eventual versão definitiva. O calendário acadêmico independe do merge.
