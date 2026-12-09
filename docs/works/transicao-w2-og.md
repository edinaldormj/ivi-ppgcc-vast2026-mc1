# Transição do Work 2 ao Og

**Decisão solicitada.** Avaliar P01–P04 sobre a revisão candidata v0.1.0 e registrar o parecer. Os testes de engenharia passaram localmente. A validação gráfica no Colab depende de sessão hospedada. As questões Q1–Q3 permanecem abertas para a etapa investigativa.

1. Abra o [relatório de execução](relatorio-w2.md), o [dicionário](dados-w2.md) e a [matriz](../traceability.csv). Confira os diffs das PRs #16 (A), #17 (B), #18 (C) e #19 (D). A revisão que contém todos os produtos está na ponta de #19.
2. Obtenha o ZIP MC1 e o pacote Maritaca pelo manifesto W1. O [roteiro de reprodução](../../data/README.md) executa os testes, os notebooks W1/W2 e a exportação. Use a saída esperada de 15 testes e seis células de código do MVP.
3. Na pasta compartilhada Work 2 — Solução mínima, confira o SHA-256 do pacote restrito com o registrado no relatório. O pacote abre diretamente as relações, os três cenários e as quatro coleções completas do Ledger. Para cada registro, use source_sha256, member e pointer. Os hashes de campo usam o valor serializado em JSON canônico UTF-8 com chaves ordenadas e separadores compactos.
4. Para revisar o episódio, abra C-W2-01 e C-W2-02. Refaça o percurso a partir de R-20460605_17_030-content. As revisões V-W2-02 e V-W2-03 registram respectivamente compatibilidade estrutural e ambiguidade semântica. O segundo parecer é do mesmo executor. O vínculo contrário explicita a limitação do texto de origem. Para W3, priorize apenas relações que possam mudar uma resposta e registre o efeito por cenário.
5. Na conta do proprietário, execute a revisão congelada no Colab e percorra S0, S1 e S2. O resultado esperado é de dois, um e dois marcadores, respectivamente. Clique no candidato S2, consulte o record_id mostrado e verifique que o retorno aponta ao campo content da mensagem 20460605_17_027. Registre no Drive a data, versões, resultado e eventual erro. A revisão pública do notebook deve permanecer com as saídas limpas.
6. As PRs foram empilhadas para manter os diffs por incremento. Após a avaliação, é possível integrar #19 em #18, depois #18 em #17, depois #17 em #16 e por último #16 na main. Conferir o destino de cada merge. Encerrar as quatro issues após verificação e registrar o parecer no repositório.

**Colaboração.** Nenhuma nova chamada a LLM externa foi necessária para executar a engenharia. A independência da futura revisão exige outro revisor, amostra congelada e registro próprio de divergências. A mobilização e o início de W3/W4 aguardam decisão do Og e do proprietário.

## Complemento do Og — 09/12/2026

O teste hospedado de 07/12 foi registrado na transição reservada do Drive: seis células, S0/S1/S2 e recuperação do campo original confirmados pelo executor. O Og aceita W2 com ressalvas não impeditivas, conforme [parecer](parecer-og-w2.md). Próximos Works seguem o [Plano v0.4](../plan.md), [metodologia](../methodology-w3.md), [Atlas](../atlas.md) e [diretrizes](diretrizes-w3-w6.md); generalização do Ledger e revisão semântica no W3, ambiente no W5. Não há autorização para iniciar W3 ou W4.
