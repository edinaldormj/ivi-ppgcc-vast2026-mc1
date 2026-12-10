# W3-F · Consolidação para avaliação do Og

Base técnica congelada em 454ec19f, governança da main em 373e5793, v0.1.0 preservada. F1 separa registros iniciais e revisões, versiona alegações e distingue o universo integral, a janela e a cobertura. F2 confronta oito campos primários. F3 preserva as hipóteses históricas e articula as respostas oficiais. F4 reconstrói e valida o Ledger e prepara os insumos V01–V07.

A pasta W3-F dentro de W3-P no Drive contém as respostas e os julgamentos reservados, inclusive os registros de exposição prévia. A proposta de adjudicação permanece aberta. A branch não inicia W4.

## Reprodução

Na raiz da branch, instale requirements.txt. MC1_INPUT e MC1_MARITACA apontam para os ZIPs originais. Execute os comandos seguintes com o pacote reservado extraído e com o conteúdo de W3-E_v1.zip em um diretório próprio.

```sh
python -m pytest -q
python -m src.w3_f /caminho/W3-E /caminho/W3-F /caminho/resultado
jupyter nbconvert --execute --to notebook notebooks/work3_f.ipynb --output /tmp/work3_f.ipynb
```

A suíte passou localmente com os dois ZIPs originais. O workflow também oferece reconstrução opcional do membro normalizado a partir do corpus público, com verificação do SHA-256 do membro original. A projeção de dados e o notebook executado com textos de mensagens ficam na área reservada.

O relatório reservado discrimina a caracterização original do Claude e os testes adaptados. A conferência da implicação K3 e a classificação de conformidade têm funções distintas. L04 é falha de integridade da referência. Deliberação e aceite competem ao proprietário e ao Og conforme o protocolo.
