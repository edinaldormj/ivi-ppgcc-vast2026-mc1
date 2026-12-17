# W5-COL · Revisão candidata

Ref. #11. Os quatro incrementos mantêm os congelamentos W3-F e W4-D da base técnica v0.3.0. A versão pública do notebook é limpa. O pacote autorizado inclui código, Atlas, insumos derivados, edição executada e logs. O ZIP oficial deve ser obtido com o responsável pelo acervo do projeto. Nunca publicar corpus, pacote, versões executadas ou endereços internos.

## Reprodução local

Exemplo em Linux e Python 3.12 a partir da raiz do repositório. Defina W5_ROOT como caminho absoluto da pasta extraída que contém BASE.sha256 e MC1_INPUT como caminho absoluto do ZIP oficial MC1. Use o notebook limpo da mesma revisão. O arquivo reservado logs/requirements-linux.txt fixa também as dependências transitivas do ambiente de referência.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-w5.txt
export MC1_REBUILD_NORMAL=1
python -m pytest -q tests
python -m src.w5 "$W5_ROOT"
python scripts/w5_kernel.py notebooks/TenantThread.ipynb "$W5_ROOT/reexecucao.ipynb"
python -m scripts.w5_figuras "$W5_ROOT" "$W5_ROOT/regeradas"
python scripts/w5_apresentacao.py "$W5_ROOT"
```

O modo acima reconstrói e verifica a normalização. Para o arquivo histórico autorizado, indique MC1_MARITACA e use MC1_REBUILD_NORMAL=0. O executor usa o kernel Jupyter no mesmo processo. O Colab hospedado não foi testado. Execute somente cadernos confiáveis. O comando opcional `python scripts/w5_leitura.py "$W5_ROOT"` recompõe TenantThread.html a partir da edição executada do pacote e confere o resumo com a saída da linha de comando. Use uma cópia para edições.

## Avaliação pelo Og

- P13. Conferir no caderno os capítulos 1–4 antes dos métodos, o detalhe do Ledger no 9 e o encerramento no 12. O teste de estrutura pode ser feito sem os dados. O teste de paridade requer W5_ROOT.
- A02. A matriz reservada relaciona cada questão às páginas, capítulos, vistas, figuras e slides. Consultar [fontes e figuras](fontes.md) e [apresentação](apresentacao.md).
- P15. Examinar créditos e ressalvas no relatório, p. 12. Preservar a ressalva de independência de P05 e P15 e os limites das auditorias externas.
- A01. Pendente do proprietário. A avaliação independente e as onze tarefas de compreensão dependem de autorização posterior. Esta revisão não inicia o W6.
