# Dados e reprodução da fundação

Os insumos permanecem no Drive. [manifest.json](manifest.json) identifica 11 arquivos por nome, tamanho e SHA-256, além de três membros do ZIP e quatro documentos W0. Os endereços e as revisões detalhadas estão no manifesto de acesso do Drive indicado em START_HERE.md. Baixe o ZIP MC1 pelo manifesto de acesso e coloque-o em `data/raw/` ou use uma variável de ambiente com caminho absoluto. Os horários sintéticos permanecem como registrados.

## Reprodução da candidata W6-N2

Use o [guia da r8.2](../docs/works/w6-n2.md) com apenas o ZIP oficial do MC1. O fluxo abaixo permanece como referência para a fundação e os notebooks históricos.

## Instalar e executar localmente

Na raiz do projeto, com Python 3.12, use um ambiente virtual. Os pacotes fixados são dependências diretas. O executor Jupyter em lote utiliza nbconvert e ipykernel. Para abrir interativamente, selecione o mesmo kernel em sua interface Jupyter. NetworkX pode ser adicionado no Work que efetivamente precisar dele.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name python3 --display-name "Python MC1"
export MC1_INPUT="$PWD/data/raw/VAST_Challenge_2026_MC1.zip"
python -m pytest -q tests
python scripts/verificar_notebook.py
mkdir -p outputs
jupyter nbconvert --execute --to notebook notebooks/verificar_ambiente.ipynb --output-dir=outputs --output=ambiente.executed.ipynb
```

O teste executado no W1 foi `python scripts/verificar_notebook.py`, em kernel Jupyter no mesmo processo. O comando nbconvert acima é a opção convencional para ambientes com sockets disponíveis.

No Windows PowerShell, ative com `.venv\\Scripts\\Activate.ps1` e defina `$env:MC1_INPUT` com o caminho absoluto. Para repetir a auditoria anterior, coloque os **quatro ZIPs** e o script original no mesmo diretório, rode `python work0_verificar.py`, redirecione a saída e compare-a com `work0_verificacao.txt`. O script resolve caminhos pela sua própria localização. A saída de referência está no Drive. No W1 a comparação integral não apresentou diferenças.

## Google Colab

Abra o notebook pelo menu Arquivo → Fazer upload de notebook. Carregue o ZIP autorizado em Arquivos ou monte seu Drive e indique o caminho na variável `source` da primeira célula. Se necessário, execute `%pip install pandas==2.2.3 altair==5.5.0` separadamente e reinicie a sessão antes de executar tudo. Não há credenciais no notebook. A sessão hospedada do Colab e o procedimento no Windows não foram testados neste Work.

## Conhecimento reutilizável

A normalização auditada do Maritaca conserva os 11 campos mapeados e a rodada das 912 mensagens. Há 86 mensagens com estado interno preenchido. Dos 749 valores de responding_to, 483 apontam para IDs existentes. Destes, 309 não apontam ao futuro e 174 apontam para a rodada das 18h de 05/06/2046. As 266 outras referências foram classificadas como menções. Os 174 candidatos mantêm o valor bruto intacto e substituem somente o segmento de rodada no alvo derivado. O teste do W1 verifica anterioridade estrita, mesmo canal e ausência de autorreferência no corpus identificado por hash. A adequação semântica de cada vínculo permanece por avaliar. Ver [contrato e cenários](../docs/evidence.md).

## Reprodução do W2

Na revisão candidata da PR #19, coloque o ZIP MC1 e `VAST2026_artefatos_2026-12-03.zip` em `data/raw/` com os nomes do manifesto. Também são aceitos caminhos absolutos em `MC1_INPUT` e `MC1_MARITACA`, respectivamente. O W2 requer os dois ZIPs. Use o ambiente do projeto e execute na raiz.

```bash
python -m pytest -q tests
python scripts/executar_celulas.py notebooks/verificar_ambiente.ipynb
python scripts/executar_celulas.py notebooks/work2_mvp.ipynb
python -m src.mc1_demo
```

O executor em lote usa a mesma sessão IPython para todas as células de cada notebook e valida a especificação Altair. Para ver os controles, abra o segundo notebook no Jupyter. A última ordem gera `outputs/W02_resultados_restritos_v01.zip`, com 11 coleções JSONL e manifesto interno. A projeção pública reproduzível fica em `data/ledger/`. O [dicionário de dados](../docs/works/dados-w2.md) registra tipos e nulos de todas as tabelas de entrada.

No Colab, abra a [revisão congelada do notebook](https://colab.research.google.com/github/edinaldormj/ivi-ppgcc-vast2026-mc1/blob/78a8f3a398fd02456344a99801f4d0659341f76f/notebooks/work2_mvp.ipynb). Carregue os dois ZIPs na área de arquivos da sessão em `/content`. A primeira célula clona o código na revisão técnica fixa. Se faltar uma dependência, instale Pandas e Altair nas versões de referência indicadas em `requirements.txt`, reinicie a sessão e execute tudo. No seletor, S0 exibe origem e alvo bruto, S1 somente a origem e S2 a origem e o candidato. Clique num marcador, copie seu record_id para a célula de consulta e confirme o ponteiro e o valor. Registre versões, resultado e eventual erro no canal de colaboração. Separe a cópia executada com trechos das versões públicas.

## Registro de encerramento W2 — 09/12/2026

A execução hospedada do MVP foi reportada como bem-sucedida em 07/12 (Chrome, Python 3.13.18, Pandas 2.2.3, Altair 6.3.0), incluindo filtros e retorno ao campo original. Consultar o parecer W2. A divergência das versões usadas permanece para harmonização no W5. Os comandos históricos acima permanecem como referência; preservar saídas restritas.
