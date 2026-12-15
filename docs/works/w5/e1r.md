# W5-E1R · Amostra de descoberta e reprodução

Revisão focalizada do TP4 para avaliação do Og e do proprietário. Referência #11. A edição E1 e a candidata anterior continuam nas respectivas revisões de origem. A reconstrução editorial integral aguarda decisão.

## Uso

Abra o candidato B autorizado em uma sessão de CPU privada e execute tudo. Selecione somente VAST_Challenge_2026_MC1.zip quando aparecer a mensagem de espera. Não é necessário montar o Drive. Uma máquina nova exige nova seleção. Na mesma máquina, o programa reconfere a cópia temporária por versão e hash. Para descartá-la, exclua o ambiente ao terminar. Confirme a origem do próprio notebook antes de executá-lo. Um selo interno confere integridade relativa ao código de confiança e não autentica um notebook substituído.

A primeira interação combina uma seleção por janela com um filtro de canal. Experimente A e B, depois o canal anônimo. A segunda mantém as mensagens fixas e alterna três regras de vínculo. As imagens estáticas preservam as comparações se o navegador bloquear scripts. O Atlas completo continua disponível localmente no pacote histórico. Não há servidor público.

Na revisão r3 a conferência final verifica 14 imagens e 2 renderizações de controle pelo nome. Repetir uma célula não altera o total de saídas distintas. Se faltar apenas a ampliação da sequência de Q1, a conferência exibe a figura e as três fichas. Se houver outras ausências, execute as células indicadas e repita a conferência. Se repetir a preparação do ambiente, execute novamente as células seguintes para reconstruir o registro de saídas.

## Reprodução técnica

O modelo em notebooks/W5E1R_modelo.ipynb mantém as células de código legíveis, sem saídas, transcrições, figuras ou recursos reservados. A geração local exige acesso autorizado aos insumos. O gerador confere a distribuição histórica, 31 origens congeladas e o inventário de 76 recursos. A lista inclui os módulos de normalização, dossiê, identidade e métricas, as duas camadas do Ledger, as licenças, o controle CLI e 11 figuras de leitura. O JSON original vem somente do ZIP do usuário. O manifesto v2 exclui a si próprio. Seu SHA-256 está fixado separadamente no gerador e no notebook.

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
