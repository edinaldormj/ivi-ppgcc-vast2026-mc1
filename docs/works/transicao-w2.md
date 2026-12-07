# Transição para o Work 2

**Situação em 07/12/2026.** O parecer do Og aceitou W1 com ressalvas não impeditivas; o proprietário autorizou o início de W2. A tag remota v0.0.1 foi verificada no commit técnico W1; a Wiki permanece sem verificação pelo conector, sem impedir W2. Consulte o [parecer](parecer-og-w1.md) e o [prompt](prompt-w2.md). Adotar o Plano Diretor v0.3 e a base de referência W1.

## Entradas

Localizar o ZIP oficial, o pacote Maritaca e a auditoria pelo nome em `data/manifest.json`. Obter os arquivos pelo manifesto de acesso na pasta Work 1 do Drive. Conferir os SHA-256 antes da leitura. Usar o JSON integral para análise semântica. O CSV achatado contém trechos de 90 caracteres. O CSV de relacionamentos preserva 309 IDs consistentes e 266 menções, com 575 campos time_order vazios. As 174 inversões estão somente na fonte integral e nos campos preservados da normalização.

## Sequência operacional autorizada

1. Rodar o notebook de infraestrutura e reproduzir a auditoria. Recuperar o mapeamento de mensagens e modelar contexto ambiental e participantes por rodada. Preservar campos nulos, chave e hora original.
2. Reconciliar as 749 referências com o JSON. Manter origem, valor bruto, tipo, alvo bruto e tempo, candidato e tempo, regra e versão, cenário, revisão semântica e justificativa. Comparar as visões S0/S1/S2. O W1 testa a estrutura e o tempo dos candidatos. Revisar primeiro os que afetam conclusões.
3. Ligar uma alegação demonstrativa a um campo primário através das quatro coleções do Ledger. A partir de uma vista, recuperar o ID e o trecho integral. Registrar comando, parâmetro, ambiente, resultado e limitação.

## Aceite e integração

Conferir 912 mensagens únicas, 23 rodadas, sete emissores, 77 posts públicos, 483 referências a IDs e 266 menções. Demonstrar conservação dos valores originais, resolução de chaves e separação entre resultados estruturais e semânticos. A coleta de dados externos e a narrativa conclusiva permanecem fora deste incremento. Submeter código, testes e relatório ao Og por PR e preservar o relatório original no Drive. As tarefas T01–T04 descrevem os produtos e critérios de aceite.

[Relatório do Work 1](relatorio-w1.md) · [Porta de entrada](../START_HERE.md)
