# Revisão metodológica e mobilização multi-LLM — W3
09/12/2026 · Plano Diretor v0.5 · D-34–D-42, complementares a D-01–D-33.

## Finalidade e estado
A investigação assiste à equipe jurídica fictícia da CivicLoom. O leitor deve compreender o problema, atores, regras e registros antes de enfrentar inferências. O W3-P depositou entregas A–E e PRs #22–26 encadeadas, ponta 454ec19f4c37ffa022812e93d82f9d55452ac58b; W3-COL depositou investigação inicial Q1 v1.0. A existência foi conferida por inventário, não o mérito. Não aceitar, integrar, sobrescrever nem refazer produtos antes da confrontação. W2 v0.1.0 preservado. W3-COL ampliado; não retirar sua autonomia. As duas contas ChatGPT não asseguram diversidade de modelo; independência de julgamento exige isolamento de conclusões e declaração de exposição.

## Ciclo investigativo
Observar e induzir padrões → abduzir mecanismos rivais → deduzir consequências observáveis e testes discriminantes → confrontar com fontes primárias, casos negativos, temporalidade, regras e cenários → revisar hipótese ou declarar indeterminação. Não confundir inferência plausível com prova; não tratar exaustividade das hipóteses como garantida. A "armadilha" é teste retrospectivo discriminante, não fabricação de eventos ou intervenção em agentes. A hipótese pode mudar; preservar versões e justificativas. Não omitir contraevidência por suspense. Gráficos respondem a tarefas e hipóteses explícitas; Atlas precede matemática na leitura, não impede exploração iterativa durante a execução.

## Matriz RACI revisada
A = responsável final pela atividade; R = executor; C = consultado; I = informado; — = não envolvido. O proprietário mantém autoridade acadêmica/metodológica; A operacional delegado ao Og não transfere autoria nem decisão final. Externos recebem tarefas circunscritas, não aprovação.
| Atividade | Proprietário | Og | W3-P | W3-COL | Gemini | Claude | Grok | DeepSeek |
|---|---|---|---|---|---|---|---|---|
| Planejar, delegar e critérios | A | R | C | C | C | C | C | C |
| Engenharia e Ledger | I | A | R | C | C | R (auditoria) | — | C |
| Investigação quantitativa Q2 | I | A | R | C | R | C | — | R (revisão) |
| Contexto/semântica Q1–Q3 | I | A | R | R | R | — | C | — |
| Normas, antecedentes e causalidade | C | A | R | R | R | — | C | C |
| Hipóteses rivais/contraevidências | C | A | R | R | R | — | R | C |
| Julgamentos cegos de amostra | I | A | R (julgamento congelado) | R | R | — | C | — |
| Teste matemático e lógico | I | A | R | R | R | C | C | R |
| Compreensão pelo público jurídico | C | A | C | R | C | — | — | — |
| Adjudicar divergências e aceitar método | A | R | C | C | C | C | C | C |
| Entrega acadêmica | A/R | C | C | C | I | I | I | I |

## Três rodadas e gates
R1 — preservar/congelar versões existentes. Gemini realiza Q1–Q3 a partir do ZIP oficial e metodologia neutra, sem respostas alheias; W3-COL amplia Q2/Q3 e revisa contexto Q1 sem ler W3-P. Congelar análises próprias antes de julgar os oito itens de W3-A_amostra_cega_v1.json. Registrar exposição prévia. Se falta acesso/execução, solicitar somente insumo necessário; usuário intermedeia. Não inventar testes.
R2 — em paralelo, Claude audita fatia W3-Ledger e reprodução de agregado no SHA congelado; DeepSeek revisa fórmulas, tabela independente de contagens e lógica K3/conformidade; Grok fase A recebe amostra cega e extrato primário por rodadas, formula mecanismos rivais e testes; não recebe julgamento W3-P nem conclusões Gemini/COL. Devoluções originais preservadas, sem integração. 
R3 — Og confere integridade, execução real, IDs, versões e cobertura dos produtos; depois confronta julgamentos P/COL/Gemini dos mesmos oito itens e resultados especializados. Somente então libera ao Grok fase B um conjunto de alegações disputadas com evidências favoráveis/contrárias, regras e origem; DeepSeek pode receber tabelas/argumentos contestados para verificação dirigida. W3-P/COL respondem divergências e corrigem por incremento; preservar versões originais. Proprietário adjudica, inclusive impossibilidade de decidir. Concordância não é verdade; se calcular proporção/κ, esclarecer unidade, poucos itens, dependência e prevalência. Aceite W3 exige Q1–Q3, P05/P09–P12, rastreabilidade, código/testes e revisão independente real, não mera lista de pareceres. P15: verificar retorno real de cada pacote obrigatório; substituição de modelo/tarefa, falha de acesso ou dispensa somente por deliberação do proprietário com impacto documentado. Não iniciar W4 por conta própria.

## Permissões e custódia
GitHub público: leitura dos arquivos autorizados por SHA; não dar credenciais nem permissão de escrita a modelos externos. W3-P/COL escrevem exclusivamente suas áreas/branches conforme protocolo; Og integra após aceite. Drive: pastas W3-EXT/01–06, com insumos e devolutivas separadas; separação operacional, não isolamento por ACL. Não compartilhar raiz, conclusões nem julgamentos antes do congelamento. O proprietário fornece anexos seletivos a cada plataforma, testa acesso e guarda a resposta original em sua pasta. Sem alteração de permissões globais. Externos só produzem arquivos ou texto para entrega; não presumir conectores, Python, Google Drive, GitHub ou capacidade de escrever. Nenhum material de outros desafios ou respostas premiadas como evidência. Nenhum trecho original/URL privada no GitHub.
Manifesto de cada pacote: ID, revisão, SHA base/corpus, entradas e checksums (quando disponíveis), escopo, acesso concedido e testado, exposição, ferramenta/modelo, execução real, saída, verificações, limites e responsável. Relatar o que viu/não viu. 

## Adendo superveniente D-43 — 10/12/2026

O proprietário revogou a indicação anterior de encerramento e autorizou revisão complementar limitada por Maritaca e Qwen. Aplicar o [protocolo complementar](revisao-complementar-w3.md) preservando W3-F e julgamentos originais. A/B separadas, exposição avaliada por item, disposição das diferenças antes da adjudicação. Nenhuma votação, nova release ou início W4.
