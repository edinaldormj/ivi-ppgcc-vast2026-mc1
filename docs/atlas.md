# Atlas do MC1 — especificação aprovada
08/12/2026 · D-26–D-33. Complementa [metodologia W3](methodology-w3.md). Planejamento, não resultado executado. Componente indispensável do notebook, sem novo Work.

## Arquitetura narrativa (ordem de leitura)
| Parte | Capítulos |
|---|---|
| I — Conhecer | 1 O desafio TenantThread; 2 Agentes, personagens e atores (V01); 3 Anatomia dos dados (V02); 4 Atlas do MC1 (V03–V07) |
| II — Compreender | 5 Caracterização do comportamento típico |
| III — Descobrir | 6 Investigação quantitativa e estatística; 7 Padrões, desvios e anomalias; 8 Formulação de hipóteses |
| IV — Investigar e validar | 9 Investigação e respostas Q1–Q3; 10 Validação lógica e contraevidências; 11 Visualização das incertezas |
| V — Concluir | 12 Conclusões e limitações |

Contextualizar Retention Optimizer, crise, fusão/embargo, problema e limites sem pressupor conhecimento prévio. V01/V02 integram o Atlas sem duplicação no capítulo 4. Ordem operacional difere da narrativa: marcos de V03 podem ser validados em Q1 antes de aparecer na abertura. Progredir cognitivamente do intuitivo ao matemático; orientar relatório, slides e vídeo sem repetição literal.
```mermaid
flowchart TD
 C[Contexto e atores] --> D[Dados e Atlas]
 D --> B[Comportamento típico]
 B --> E[Estatística e anomalias]
 E --> H[Hipóteses e investigação Q1 a Q3]
 H --> V[Validação e contraevidências]
 V --> I[Incertezas e conclusões]
```

## Catálogo e rastreabilidade What–Why–How
IDs V01–V07 do Atlas: usar namespace Atlas-V01…Atlas-V07 em metadados/testes, evitando colisão com requisitos V01–V03 do formulário oficial.
| ID | What (campos/fontes) | Why | How e cobertura mínima | Qs / tarefas |
|---|---|---|---|---|
| V01 | Enunciado, agent_id/role/label, participantes, contexto, menções confirmadas | Identificar domínio e papéis | Grafo conceitual tipado: TenantThread, sete agentes, CEO, CivicLoom, HarborCrest (projeto), SaltWind, ResidentIQ, reguladores, clientes e externos relevantes. Arestas rotuladas e fundamentadas; não confundir ator mencionado com emissor | Q1–Q3; T05–T07/T09 |
| V02 | rounds/hour/communications/participants/environment_context, todos campos/subcampos e categorias observadas | Compreender esquema, unidades, cobertura | Árvore geral + ramos detalhados: agente/papel/rótulo, canais, tipos, internal_state, recipients, responding_to, ações declaradas, metadados, mercado, notícias, alertas, prazos, externos. Contagens computadas; distinguir derivações de campos originais | Q1–Q3; T05–T07/T09 |
| V03 | hour, timestamp, content, contexto, prazos e registros | Ordenar marcos e contextualizar | Timeline geral e 05/06/2046; fonte por evento, distinguir registro/declarado/interpretação; separar divulgação indevida, notícia externa e fim formal do embargo | Q1/Q3; T05/T07/T09 |
| V04 | Mensagens, canal, tipo, agente, internal_state, participants/declared_action, tempo | Comparar atividade e composição | Barras/pontos/heatmaps; 23 rodadas e detalhe 05/06; volume, agentes, canais, tipos, estados internos, ações declaradas. Absoluto/proporção, denominadores; não confundir rodadas esparsas com horas comparáveis | Q2/Q3; T06/T07/T09 |
| V05 | Mensagens, participantes, disponibilidade, alertas, eventos, autorizações, contexto, S0–S2 | Acompanhar quem, quando, contexto | Raias sete agentes, geral/dia/episódio; trilhas externas, público/interno, estados, ações, decisões, supervisão; filtros, fontes e marcas distintas; não inferir causalidade da sequência | Q1/Q3; T05/T07/T09 |
| V06 | recipients, responding_to, menções provisórias, S0–S2, canal e tempo | Explorar intensidade, grupos, mudanças relacionais | Grafos empíricos por tipo de relação, período/canal, peso definido, posições fixas para comparar. ALL coletivo. Distinguir documentado bruto, inversão, menção, inferência, candidato e revisão; IDs e registros acessíveis | Q1–Q3; T05–T08/T09 |
| V07 | environment_context/market_snapshot: preço, variação, sentimento, hashtags, notícias, mídia, ações externas, alertas, indisponibilidade, prazos | Contextualizar comunicações | Pequenos gráficos e trilhas temporais coordenadas; sentimento de mercado ≠ do participante, lacunas ≠ zeros; não interpolar nem atribuir causalidade por coincidência | Q1–Q3; T05–T07/T09 |

Cada vista empírica identifica hash/versão, unidade, campos, função/consulta, filtros, cenário, denominador, IDs/pointers ou consulta reproduzível e teste. V01 conceitual com fonte das ligações; V02 esquema e contagens calculadas; V03 catálogo de eventos rastreável. V03–V07 geradas por código executável Python/Pandas/Vega-Altair no notebook, NetworkX se necessário. Não promover wireframes ilustrativos a resultados. Projeção pública sem corpus, links/IDs do Drive ou outputs restritos.

## Design
Munzner: domínio, abstração What–Why–How, codificação/interação, implementação e avaliação. Shneiderman: visão geral, zoom/filtro, detalhes sob demanda. Marcas/canais, Gestalt, storytelling, contraste/legendas, posição/comprimento para quantidades, forma/rótulo redundantes à cor. Seleção temporal/por agente/canal quando útil, coordenação essencial por recorte comum; sincronização avançada opcional. Manter posições dos nós e escalas comparáveis. Evitar decoração, duplicação, congestionamento. Não converter resíduo em confiança causal; distinguir ausente, zero, hipótese e observação. Acesso à origem ou consulta agregada reprodutível.

## Reuso e execução
Reusar diagnóstico W0-01, inventário/adendo 04, mapa mental a localizar ou recompor do dicionário, mc1_overview.webp e mc1_swimlanes.webp como referência (corrigir rótulos, sobreposição, semântica de arestas), normalização auditada sem descartar inversões; W2 tabelas messages/participants/rounds, dicionário, relações S0–S2, Ledger/MVP; notebook Altair do professor como referência de interação. Não repetir engenharia W2.
W3-A esboços V01–V02, V04 e preparação V06; W3-B eventos V03, raias V05 e episódios V06; W3-C V04/V06, contingências e resíduos; W3-D antecedentes V03, contexto V07, alertas e supervisão V05; W3-E revisão e rastreabilidade. W4-A Atlas/identidade; W4-B vistas estatísticas/investigativas; W4-C interatividade, coordenação e incerteza; W4-D avaliação e eventual ensaio. W5 narrativa modular e integração notebook/relatório/slides/vídeo. W6 reexecução e compreensão. Execução depende de autorização específica e integração W2.
 
## Prioridades e aceite
P0: V01–V07, narrativa, temporais, raias, grafos conceituais/empíricos, filtros essenciais, geração por código, rastreabilidade, distinção de estados e incertezas e núcleo metodológico D-18–D-25/D-33. P1: árvore expansível, coordenação avançada, filtros combinados, comparações simultâneas, detalhe enriquecido, ajuste por composição, matriz piloto. P2: animação, layouts dinâmicos, comunidades/métricas avançadas, inferência formal, experimento avançado de incerteza e lógica deôntica condicional. Reduzir sofisticação, não eliminar famílias obrigatórias.
Aceite W3/W4: sete famílias com cobertura mínima; campos/contagens validados, filtros/seleções/detalhes funcionais quando aplicáveis; fontes resolvem, relações e incerteza explícitas; legenda/contraste, comparação temporal correta. W5: notebook modular executável do zero, cinco partes/doze capítulos, Atlas anterior aos métodos sofisticados, coerência das entregas. W6: testar reprodução e onze perguntas: problema, agentes/atores, papéis, tipos de dados, estrutura, acontecimentos, comunicações, mudanças de atividade, pressões externas, limitações, observação versus inferência. Registrar respostas localizáveis, evidências, acertos/lacunas e correções; preferir leitor sem conhecimento prévio, se não disponível revisão estruturada explicitamente não equivalente a teste de usuário.

## Cronograma
Acréscimo bruto estimado 8–13 h de projeto (1–2 domínio/esquema, 2–3 exploração, 3–5 design, 1–2 integração, 1 auditoria), parcialmente absorvível por atividades previstas e sobreposto à exploração quantitativa; não é medição nem somar automaticamente as estimativas. Meta 18/12, prazo 20/12 e contingência 19–20 preservados, marcos flexíveis. Caminho crítico integração W2 → W3/W4 parcialmente paralelos → W5 → W6. 

## Complemento narrativo aprovado — D-38–D-40 e D-42

Público-alvo: equipe jurídica fictícia da CivicLoom. A narrativa explica o incidente, atores, regras, dados e limites antes das estatísticas; pergunta jurídica concreta antes de gráfico. Preservar V01–V07, cinco partes e doze capítulos aprovados. Seis atos são camada editorial sobre a progressão original do W0 (sete objetivos cognitivos), não redivisão operacional.

| Ato | Capítulos | Objetivo cognitivo |
|---|---|---|
| I — O incidente | 1 | Conhecer |
| II — Cena e envolvidos | 2–4 | Conhecer, compreender, explorar |
| III — O que era normal? | 5–7 | Descobrir (compreender comportamento) |
| IV — Possíveis explicações | 8–9 | Explicar |
| V — Colocar hipóteses à prova | 10–11 | Validar |
| VI — O desfecho | 12 | Comunicar |

Indução, abdução, dedução, confrontação empírica e revisão atravessam a operação; testes discriminantes retrospectivos, não fabricação de eventos. Suspense deriva da descoberta, nunca ocultação de evidência contrária. Epígrafes de Sherlock Holmes após verificar obra e passagem no original, tradução própria indicada; não usar literatura como argumento empírico. Conclusão pode ser indeterminada; não alegar que hipóteses esgotam possibilidades. Avaliar compreensão por público não técnico em W6.

## Correspondência vigente · W6-N2, 19/12/2026

A [matriz de correspondência](works/w6-n2.md#matriz) segue a revisão 4 do relatório W6-B4, aceita pelo Ogf para orientar a apresentação do W6-C. Os 15 identificadores editoriais remetem às vistas já existentes na E1R-r8.2. A numeração interna do notebook e os artefatos das sete famílias W4-D permanecem inalterados.

| Relatório | Vista da E1R-r8.2 | Referência |
|---|---|---|
| 04A e 04B | 6.4.1 · resíduos por canal e por tipo, respectivamente | V04 |
| 04C | 6.3 e 6.3.1 · sala paralela e comparação com as três expectativas | V04 e Q2 |
| 06A | 7.2.1 · intervenções e sinais | Q3 |
| 06B | 7.3.1 · antecedentes e resposta | Q3 |
| 06C | 7.4.1 · autoria por rodada | V05 |
| 07 | 9.2.1 · eixo em minutos da ordem e das confirmações. A seção 9.1 contextualiza a sequência. | Q1 |

A edição acadêmica integral é a referência visual do relatório. A projeção pública simplificada reconstrói as vistas com o ZIP oficial e pode apresentar outra disposição gráfica.
