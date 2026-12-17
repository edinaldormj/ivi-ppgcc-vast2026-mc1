# W5-E1R · Amostra de descoberta e reprodução

Revisão focalizada do TP4 para avaliação do Og e do proprietário. Referência #11. A edição E1 e a candidata anterior continuam nas respectivas revisões de origem. A reconstrução editorial integral aguarda decisão.

## Uso

Abra o candidato B autorizado em uma sessão de CPU privada e execute tudo. Selecione somente VAST_Challenge_2026_MC1.zip quando aparecer a mensagem de espera. Não é necessário montar o Drive. Uma máquina nova exige nova seleção. Na mesma máquina, o programa reconfere a cópia temporária por versão e hash. Para descartá-la, exclua o ambiente ao terminar. Confirme a origem do próprio notebook antes de executá-lo. Um selo interno confere integridade relativa ao código de confiança e não autentica um notebook substituído.

A primeira interação combina uma seleção por janela com um filtro de canal. Experimente A e B, depois o canal anônimo. A segunda mantém as mensagens fixas e alterna três regras de vínculo. As imagens estáticas preservam as comparações se o navegador bloquear scripts. O Atlas completo continua disponível localmente no pacote histórico. Não há servidor público.

A r7 separa a abertura baseada no enunciado dos achados nos registros. Apresenta as três perguntas, acompanha os gráficos e reúne as respostas na ordem oficial ao fim do percurso. O capítulo 11 explica os nove testes, mantém as classificações da base e destaca a diferença entre uma condição incerta e uma regra não aplicável. A leitura apresenta os sete agentes de IA da TenantThread antes da primeira figura. O glossário liga os cargos aos nomes curtos e aos identificadores do JSON. A documentação usa outros identificadores para Redes Sociais e Conformidade. Integridade trata da segurança da plataforma. Os nomes originais permanecem nas consultas e capturas do Atlas.

A r7 usa mensagem para cada registro de comunicação. Explica presença e relação de envio com um exemplo e define as quatro janelas. Diferencia as listas do contexto das publicações, assinala três cotações duvidosas e separa as cinco mensagens de Q3 em quatro datas sem sobrepor horários. O capítulo 8 explicita as sete hipóteses e o capítulo 10 acompanha um único envio de referência em três cenários. A cronologia adaptada usa os cinco registros de Q3 sem alterar os arquivos do Atlas.

A r7 incorpora a figura rotulada dos cinco registros de Q3. Confere cada ponto com o arquivo original. As sete hipóteses trazem a motivação e as referências da etapa W3-F.

O painel distingue a distância horizontal em mensagens do resíduo de Pearson. O indica o total observado e E, o esperado pelo modelo. O sinal de O − E indica se a contagem ficou acima ou abaixo da expectativa. Para E igual a zero, a diferença continua definida e o resíduo fica indefinido.

A revisão r7 verifica 16 imagens e 2 controles pelo nome e confere as nove linhas da tabela lógica. Se faltar o mapa dos agentes, o panorama o recupera. Repetir uma célula não altera o total de saídas distintas. Se faltar a ampliação da sequência de Q1, a conferência exibe a figura e as três fichas. Se houver outras ausências, execute as células indicadas e repita a conferência. Se repetir a preparação do ambiente, execute novamente as células seguintes para reconstruir o registro de saídas.

## Reprodução técnica

O modelo em notebooks/W5E1R_modelo.ipynb mantém as células de código legíveis, sem saídas, transcrições, figuras ou recursos reservados. A geração local exige acesso autorizado aos insumos. O gerador confere a distribuição histórica, 31 origens congeladas e o inventário de 79 recursos. A lista inclui os módulos de normalização, dossiê, identidade e métricas, as duas camadas do Ledger, as licenças, o controle CLI e 14 figuras de leitura. O JSON original vem somente do ZIP do usuário. O manifesto v2 exclui a si próprio. Seu SHA-256 está fixado separadamente no gerador e no notebook.

Em ambiente com requirements-w5.txt, a partir da raiz, indique caminhos absolutos em W5_PACOTE, KIT, DESTINO e W5_MC1. KIT contém FIGURAS e a licença Lucide. DESTINO fica fora do Git. O argumento final opcional é o caminho de fontes/textos.json do pacote técnico, para incluir a prosa da prévia. O comando sem argumentos sincroniza o modelo público com as funções de preparação e interação.

```sh
python -m scripts.w5r_notebook "$W5_PACOTE" "$KIT" "$DESTINO" "$TEXTOS_JSON"
export W5R_RECURSOS="$DESTINO/recursos.bin"
export W5R_MC1="$W5_MC1" MC1_INPUT="$W5_MC1" MC1_REBUILD_NORMAL=1
python scripts/w5_kernel.py "$DESTINO/E1R_Colab.ipynb" "$DESTINO/execucao.ipynb"
python scripts/w5_kernel.py notebooks/W5E1R_modelo.ipynb "$DESTINO/modelo.executed.ipynb"
python -m pytest -q tests/test_w5r.py
```

A execução local usa kernel no mesmo processo. Os testes do seletor simulam retorno, cancelamento e interrupção. O ensaio em CPU hospedada, a instalação no ambiente do dia e a interação com o seletor real permanecem pendentes. A comparação com a CLI usa igualdade para contagens e tolerâncias absoluta e relativa de 1e-10 para ponto flutuante. O teste da imagem decodificada não substitui o teste dos controles no navegador.
