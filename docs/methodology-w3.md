# Investigação quantitativa e validação lógica — W3
08/12/2026 · D-18–D-25 e D-33 aprovadas. Especificação de planejamento; não constitui resultados de investigação. Fonte interna: Work 0, documento 04 — Adendo metodológico — Investigação quantitativa e validação lógica (v1.0), no Drive autorizado. Reusar W2 após sua integração e preservar seus dados, código e MVP.

## Organização e dependências
| Incremento | Escopo e saída | Tarefas |
|---|---|---|
| W3-A | Generalizar Ledger; reproduzir contagens; inventário categórico, períodos provisórios, agregações, exploração quantitativa e relacional inicial, catálogo de pistas, vistas descritivas iniciais do Atlas | Transversal T05–T08 |
| W3-B | Q1: reconstrução, marcos de divulgação/embargo, decisões, autorizações, mecanismos e alternativas; refinar janelas, V03/V05/V06 | T05 |
| W3-C | Q2: baseline, contingências, expectativas, resíduos, comparação intra-agente e composição, V04/V06 | T06 |
| W3-D | Q3: antecedentes, recorrências, regras, ações observáveis, supervisão, conformidade e contexto V03/V05/V07 | T07 |
| W3-E | Revisão adversarial, verificação de deduções centrais, contraevidências, revisão independente e sensibilidade S0–S2; consolidar respostas e incertezas | T08 |

Exploração transversal curta, iterativa, não bloquear Q1–Q3 enquanto se esgotam combinações. Estimativa incremental quantitativa de 3–5 horas de projeto, não medida; evitar dupla contagem do esforço do Atlas. W4 pode avançar com bases estáveis após autorização específica. Não iniciar qualquer Work com esta especificação.

```mermaid
flowchart TD
 W2[Base W2 integrada] --> A[W3-A: Ledger e exploração]
 A --> H[Catálogo de pistas e hipóteses]
 H --> Q1[W3-B: Q1]
 H --> Q2[W3-C: Q2]
 H --> Q3[W3-D: Q3]
 Q1 -->|Refinar janelas| A
 Q2 -->|Novos padrões| H
 Q3 -->|Antecedentes| H
 Q1 --> R[W3-E: revisão adversarial]
 Q2 --> R
 Q3 --> R
 R --> T{Premissas e evidências sustentam?}
 T -->|Contradição| H
 T -->|Sim| L[Conclusão qualificada no Ledger]
 T -->|Insuficiência| I[Indeterminação no Ledger]
 L --> W4[Design e incerteza W4]
 I --> W4
 A -.-> W4
```

## Exploração descritiva e controle de unidades
Usar 912 mensagens, 23 rodadas/contextos, 100 presenças agente–rodada, sete emissores e 77 posts públicos como controles herdados do W2; reproduzir sobre dados integrados. Separar contagem de mensagens, destinatários expandidos, subcampos internos multilabel, presenças, ações declaradas, eventos de contexto e vínculos. ALL coletivo, listas vazias e nulos distintos de zero; não confundir ausência de registro com ausência de ação/pensamento. Documentar cardinalidades de junções, evitar produto cartesiano. Agente ID, papel, rótulo distintos de atores textuais. Classificar temas/menções com rubrica, fonte e revisão; não assumir 266 menções provisórias como relações válidas. Canal e tipo não são evidências independentes.

Janelas operacionais iniciais A (17/05–04/06, 13 rodadas), B (05/06 09h–16h59, 8), C (17h–17h59, 1), D (18h–último registro, 1), datas simuladas 2046. Contagens históricas A/B/C/D 417/384/55/56, a reproduzir, não resultados novos. Não chamar C vazamento nem D pós-embargo sem validar os instantes do ato indevido, notícia externa e liberação formal; separar dentro da rodada se necessário. Não extrapolar dias posteriores inexistentes. Rodadas esparsas versus horárias: usar proporções, exposição/atividade por agente–rodada, explicitar denominadores, não taxas horárias comparáveis. A pode incluir sinais antecedentes; testar janelas alternativas quando conclusão sensível.

Reproduzir programaticamente tabelas do adendo 04 (channel e message_type por janela) e inventário de categorias. Se houver divergência, documentar e reconciliar, sem alterar original. Pistas H01 fragmentação, H02 concentração de action, H03 anonymous_post são hipóteses históricas a testar, nunca conclusão ou lista exaustiva. Buscar novas regularidades, explicações alternativas, contraexemplos e efeitos de composição/registro.

Cruzamentos prioritários: agent_role × channel/type/period; channel × type; channel/type × período; agente × canal × período; remetente × destinatário × período; cada subcampo de internal_state × período; responding_to por classe/qualidade × período. Para participantes: papel × action_classification/sentiment_at_turn; período × ações; disponibilidade × atividade. Contexto, alertas, mercado e prazos alinhados temporalmente. Escolher cruzamentos relevantes, não mineração indiscriminada.

## Expectativas e resíduos
O_ij observado, totais de linha T_i e coluna T_j, N total. Independência global: E_ij=T_i*T_j/N; resíduo de Pearson r=(O-E)/sqrt(E); soma r² é estatística de Pearson para tabela de independência. Baseline A: p_i,A=O_i,A/N_A, E_i,t^(A)=N_t*p_i,A; calcular diferenças de proporção, excesso e resíduo descritivo sob referência A, não tratá-lo como teste qui-quadrado de independência. Considerar ajuste de composição E_i,t^(A,aj)=sum_g N_g,t*p_i|g,A; relatar cobertura e casos sem baseline, não imputar nem ocultar agentes excluídos. Se E=0, resíduo indefinido; identificar zero observado/estrutural e surgimento da categoria. Expectativas pequenas e margens esparsas sinalizadas. Célula side_huddle×B histórica O=72, E_ind=111*384/912≈46,74, r≈+3,70, E_A=384*12/417≈11,05: exemplo aritmético a reproduzir, não confirmação empírica.

Separar observado, típico empírico, esperado estatístico (modelo explicitado) e esperado normativo (regras aplicáveis). Dependência entre mensagens, agrupamento por agente/rodada, cobertura desigual, seleção de cruzamentos e baseline estimada limitam inferência; não converter r em escore-z, probabilidade, significância, culpa ou causalidade. Não exigir testes formais; se usados, justificar modelo, agrupamento, multiplicidade e pressupostos. Relatar proporções condicionais/intra-agente, denominadores e sensibilidade. Resíduos exploratórios divergentes centrados em zero, O/E/r e denominadores disponíveis.

## Validação lógica e conformidade
Para cada dedução central, delimitar proposições, evidências das premissas, regra e escopo temporal/ator, inferência, alternativa, contraevidência e conclusão. Validade lógica não garante veracidade empírica nem causalidade. Evitar afirmação do consequente e confundir relato com execução.
Lógica forte de Kleene, P→Q=¬P∨Q; V=sustentado, I=indeterminado, F=contradito. Linhas P, colunas Q V/I/F:
| P/Q | V | I | F |
|---|---|---|---|
| V | V | I | F |
| I | V | I | I |
| F | V | V | V |
Separar aplicabilidade de implicação material. Matriz operacional: P=F não aplicável; P=I ou Q=I com P≠F indeterminado; P=V,Q=V conforme; P=V,Q=F violação demonstrada. Indicador adicional de evidências em conflito. Não forçar I a V/F. Ausência de autorização registrada não prova ausência de autorização. Regra estrutural de temporalidade não é infração de domínio. R01 embargo, R02 autorização, R04 indisponibilidade, R05 revisão Judge exigem fonte normativa, vigência, condições, exceções e aplicabilidade; R03 temporalidade é integridade; R06 ação declarada/corroboração é teste de evidência, não obrigação. Não inventar protocolo. Lógica deôntica somente se útil: O(p), P(p), proibição F(p)=O(¬p); testar norma, aplicabilidade, exceções, fato e cronologia; uma violação não demonstra causa do incidente. Sem provador ou classificação normativa exaustiva. Piloto de conformidade quando útil.

## Generalização do Evidence Ledger (sem modificar W2 retroativamente)
Manter quatro coleções, IDs/versionamento, hashes e projeções pública/restrita. Adaptar em W3 o contrato e validador para registros message, round/context e participant (chave de unidade + JSON Pointer, campo e hash); evidência derivada com identificador de tabela/célula/consulta, código/versão/hash da base, filtros, unidade, período, cenário, denominador, modelo/fórmula e IDs/pointers ou conjunto de registros reproduzível. Não duplicar texto primário. Ligar alegação a agregado e permitir reproduzir e rastrear registros originais. Registrar método de descoberta, premissas, regras, contraevidências, alternativas, revisão, conflitos, sustentação qualitativa e histórico. Preservar MVP e testes W2; testar leitura das versões anteriores, vínculos órfãos, duplicatas, hashes, resolução de cada tipo de registro, reprodução de uma célula quantitativa, projeção pública e retorno da vista ao original. Não divulgar corpus ou links/IDs de acesso ao Drive. Revisores independentes examinam mesma amostra crítica antes de comparar respostas; evitar ancoragem em conclusões externas. Adjudicar divergências com proprietário/Og; não presumir participação externa.

## Produtos, aceite e prioridades
P0: Ledger generalizado, contagens reproduzidas, definição temporal, frequências absolutas/relativas/conjuntas básicas e condicionais relevantes, contingências, dois modelos de expectativa, cálculo de resíduos de Pearson (mínimo uma tabela O/E/r verificada), catálogo de pistas, Q1–Q3, teste lógico das deduções centrais e indeterminação, rastreabilidade e revisão, Atlas V01–V07 (D-33). P1: mapas de resíduos e comparação intra-agente/ajuste por composição, sensibilidade de janelas, análise relacional, matriz piloto de conformidade e interatividade avançada. P2: aplicação deôntica condicional (pode elevar se pertinente), matriz completa, inferência estatística formal, experimentos avançados de incerteza e redes. Simplificar extensão, não remover núcleo P0 nem Q1–Q3. Produtos: scripts/notebook reproduzível, tabelas com denominadores/filtros, catálogo de hipóteses incluindo novas pistas e alternativas, protocolo lógico, Ledger ampliado, visuais exploratórios e relatório/transição W4. Critérios: totais reconciliados ou diferenças justificadas, fontes e janelas verificadas, O/E/r com zeros tratados, teste lógico aplicabilidade separado de verdade material, conclusões com evidência/alternativa/contraevidência, S0–S2 e revisões, teste de reprodução e rastreabilidade. Reportar o que não viu/executou/testou. Prazo/meta preservados, sem novo Work.
