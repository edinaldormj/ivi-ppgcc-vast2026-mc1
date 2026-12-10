# EXT-CLA-01 — Claude | auditor técnico delimitado
Leia [condições comuns](comum.md). Não reproduza Q1–Q3 nem reimplemente a solução. Fatia congelada: candidato W3-P 454ec19f4c37ffa022812e93d82f9d55452ac58b; base W2 v0.1.0. Acesse somente:
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/src/w3_ledger.py
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/src/w3_query.py
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/tests/test_w3_a.py
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/src/mc1_ledger.py
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/src/mc1_data.py
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/tests/test_w2_ledger.py
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/requirements.txt
- https://github.com/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/454ec19f4c37ffa022812e93d82f9d55452ac58b/docs/evidence.md
Dependências adicionais somente se indispensáveis, solicitar ao Og. Não abrir notebooks, relatórios, claims/outputs investigativos. Use fixture sintética pequena com mensagem, participante, contexto e agregado; se testes reais precisarem do ZIP oficial, solicite ao proprietário e confirme hash, sem consultar achados. Não modificar o projeto. 
Tarefa: conferir contrato, chaves, versão e ponteiros/hashes, cardinalidades, preservação W2, recuperação de agregado e query, tratamento de registros órfãos/inválidos, compatibilidade e projeção pública. Testar pelo menos um caso positivo e negativo com dados de fixture; se ambiente permitir, executar testes existentes delimitados e informar comandos/saídas, sem presumir que passaram. Indicar dependência ausente ou cobertura insuficiente. 
Entregar parecer curto com achado, severidade, arquivo/linha, reprodução, impacto em Q1–Q3, correção mínima proposta ou teste complementar, versão, logs. Aceite: examinar código real no SHA correto; distinguir execução de leitura; ao menos um percurso rastreável de registro/agregado e um teste negativo ou explicitação da impossibilidade; sem demanda de reescrever pipeline. 
