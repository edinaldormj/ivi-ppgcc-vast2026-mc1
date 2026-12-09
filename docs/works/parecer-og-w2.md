# Parecer do Og — Work 2

Avaliação de 07/12/2026, formalizada em 09/12/2026 após autorização expressa do proprietário. **Aceito com ressalvas não impeditivas.** Candidato técnico `ec969b9396c758f854557d62c55af63f792db5cf`. D-01–D-33 preservadas; revisão do plano v0.4 independente do release técnico v0.1.0.

| Incremento | Parecer | Fundamentação |
|---|---|---|
| W2-A/P01 | Aceito | Tabelas 912 mensagens, 100 participações, 23 contextos e chaves/proveniência; campos preservados |
| W2-B/P02 | Aceito | 912 origens, 163 nulos, 749 preenchidos, 483 IDs (309 anteriores e 174 futuros), 266 menções provisórias; 174 candidatos anteriores distintos e mesmo canal; S0/S1/S2 |
| W2-C/P03 | Aceito com ressalva | Duas alegações, nove registros, nove vínculos, três revisões; versão/hash/ponteiro e projeções; validador ainda especializado em mensagem/episódio |
| W2-D/P04 | Aceito | MVP reproduzível, cinco marcadores e consulta à origem; Colab posteriormente reportado como validado |

## Evidências e limites

Parecer anterior do Og: conferência do código, relatórios, notebook, pacote restrito e hashes; comparação dos 912 registros, 100 participações, 23 contextos e nove campos do Ledger; 11 coleções do pacote conferidas; classificação ambígua do episódio C-W2-02 adequada. O candidato não prova intenção de resposta. O executor reportou 15 testes locais aprovados e seis células W2/quatro W1 executadas. A transição reservada registra teste hospedado em 07/12 no Chrome/Colab (Python 3.13.18, Pandas 2.2.3, Altair 6.3.0), seleção S0/S1/S2 (2/1/2 marcadores) e retorno de R-20460605_17_027-content ao JSON original. Esses testes não foram reexecutados nesta integração; não se afirma validação independente do Colab. Nenhuma revisão externa das outras relações foi realizada pelo Og nesta etapa.

## Ressalvas e encaminhamentos

- W3-A: generalizar Ledger para mensagens, participantes, contexto e agregados conforme D-23, mantendo compatibilidade MVP; não reabrir W2. W3-B–E: revisão semântica seletiva e independente das relações relevantes, alternativas e sensibilidade S0–S2. Não promover candidatos ou pistas a fatos.
- W5: harmonizar versões de dependências e reprodução; W6 auditar. LLMs externas conforme mobilização; Wiki não verificada. Registro do Colab incorporado à documentação, sanando a divergência histórica.
- Integração: merges preservando histórico das PRs #19→#18→#17→#16; conciliar documentos com Plano v0.4, manter código, testes, notebook e projeções públicas idênticos ao candidato. Encerrar issues #1–4 após conferir a integração. Tag v0.1.0 a publicar na revisão integrada pelo proprietário.
- Não iniciar W3/W4 sem autorização específica. D-18–D-33, Atlas V01–V07 e método quantitativo/lógico mantidos. Nenhuma conclusão investigativa antecipada. Preservar corpus e resultados restritos fora do GitHub público.
