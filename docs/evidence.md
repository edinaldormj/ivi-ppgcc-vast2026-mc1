# Evidence Ledger · contrato inicial v0.1

O objetivo é permitir que cada conclusão de Q1–Q3 seja percorrida até os campos originais e que revisores possam registrar interpretações divergentes. O W2 implementará quatro coleções JSONL em UTF-8; cada linha será um objeto. O W1 reserva nomes e define os contratos.

| Coleção | Chave persistente | Campos mínimos |
|---|---|---|
| claims | claim_id | versão, questões Q1/Q2/Q3, texto da alegação, classe epistemológica, estado, cenário, alternativas, sustentação, justificativa, responsável |
| records | record_id | hash da base, membro do ZIP, caminho do campo no JSON, message_id ou chave de rodada/participante, horário original, agente/canal se aplicável, trecho fiel, versão |
| links | link_id | claim_id, record_id, papel favorável/contrário/contextual, cenário, versão da regra, justificativa e responsável |
| reviews | review_id | claim_id e versão revisada, revisor, data, parecer, níveis verificados, contraevidências buscadas, alternativas, divergências, adjudicação e revisão anterior |

IDs independem do texto e da posição de uma linha derivada. Alterações preservam o ID lógico e acrescentam versão, data e referência à revisão anterior. Um vínculo pode citar o mesmo registro para alegações distintas. A interface deve resolver coleção, versão, cenário e campo primário. Cada figura ou resposta recebe uma referência aos claims utilizados. Rejeitar IDs duplicados na mesma versão e vínculos órfãos. Usar valor ausente explícito quando um campo for inaplicável.

**Classes.** Observação, declaração de agente, fato corroborado, associação temporal, inferência sustentada, hipótese causal, contraevidência e insuficiência. A declaração registra o que o agente afirmou. Avaliar separadamente o conteúdo da declaração e a ação alegada.

| Validação | Pergunta de revisão |
|---|---|
| Estrutural | O alvo existe? O identificador e o campo resolvem para a base correta? |
| Temporal | O alvo precede a origem? A simultaneidade, a inversão ou a falta de hora estão explícitas? |
| Semântica | O conteúdo integral, os interlocutores, o canal e o contexto sustentam a interpretação? Registrar aceita, rejeitada ou ambígua com razão. |
| Causal | Há mecanismo documentado, alternativas examinadas e evidências compatíveis com a direção proposta? |

**Sustentação.** Forte exige corroboração e exame de alternativas; moderada admite lacunas entre indícios convergentes; fraca corresponde a indício isolado ou ambíguo; insuficiente registra ausência de base para decidir; contradita registra evidência incompatível. Guardar a justificativa em texto. A escala é qualitativa.

**Revisão independente.** Congelar corpus, cenário e versão das alegações. Dois revisores examinam separadamente a mesma amostra crítica, localizam origens e procuram contraevidências. Registrar concordância, divergências e justificativas. O proprietário adjudica divergências consultando o original. A falta de registro restringe o que se pode observar.

**Cenários.** S0 mantém todas as referências brutas, inclusive inconsistentes e menções. S1 conserva o original para auditoria e exclui arestas temporais inconsistentes do uso inferencial. S2 acrescenta os candidatos em campos próprios e identifica regra e revisão individual. Menção permanece categoria própria nos três. Registrar por claim se a conclusão persiste, enfraquece, muda ou se torna indeterminada. Priorizar revisão semântica das relações que alteram uma resposta.

## Termos para Q2 e Q3

Comportamento esperado decorre de regras e atribuições documentadas. Comportamento típico é o padrão empírico observado em um recorte de referência definido. Comportamento observado é a conduta registrada em um episódio específico. Comparar essas três referências por agente e papel, documentando exceções e limitações de exposição.

## Limite de publicação (Og, 06/12/2026)

O GitHub é público. A coleção completa com trechos originais e os resultados que contenham conteúdo do corpus ficam em ambiente local/Drive autorizado; a projeção pública usa os mesmos IDs, versões, hashes e caminhos internos, sem trechos do corpus nem URLs/IDs de acesso ao Drive. Não comitar originais, saídas de notebook com esses conteúdos ou credenciais. O W2 documenta a transformação entre projeções e testa integridade e resolução local. Rastreabilidade para colaboradores autorizados não equivale a publicação integral.
