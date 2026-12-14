"""Monta o caderno técnico limpo diretamente do código de preparação e do teste v1."""
from pathlib import Path
import nbformat as nb

RAIZ = Path(__file__).resolve().parents[1]


def notebook():
    anterior = nb.read(RAIZ/"notebooks/TenantThread.ipynb",4)
    c = []
    def add(tipo, texto, nome):
        cel = getattr(nb.v4,"new_"+tipo+"_cell")(texto.strip())
        cel.id = nome
        if nome=="e1-funcoes":
            cel.source = "#@title Verificação local dos arquivos e do ambiente\n"+cel.source
            cel.metadata["cellView"] = "form"
        c.append(cel)
    add("markdown","""# 221B · Preparação para o Colab
**E1 · Ensaio técnico com o W5 v1 preservado** · Dados sintéticos, consultoria fictícia. Este arquivo testa a preparação antes da nova edição. Os resultados gerados são de uso interno.

1. Use uma sessão Python privada e limpa. Para enviar, deixe os dois campos vazios e selecione **juntos** W5-COL_221B_v1.zip e VAST_Challenge_2026_MC1.zip quando o seletor aparecer. A ordem e o nome são livres. Use os originais.
2. Se o Drive já estiver montado, copie os dois caminhos absolutos nos campos da primeira célula. Em Jupyter local também é possível indicar W5_PACOTE e W5_MC1 no ambiente. Não é necessário o ZIP de normalização.
3. Execute todas as células em ordem. A instalação automática busca apenas complementos ausentes. Se houver aviso de versão, reinicie o ambiente, confira os dois caminhos ou reenvie os arquivos e execute desde o início. Para trocar de pacote, inicie uma sessão limpa.
4. Confira o quadro de validação e a última célula. Guarde as saídas somente em local autorizado. Para investigar com filtros, extraia o W5 no computador e abra atlas/index.html localmente. O Colab exibe figuras incorporadas, sem publicar o Atlas.

O teste reaproveita as consultas de v1. A validação da edição v2 dependerá do novo manifesto após autorização.""","e1-guia")
    add("code",'''PACOTE_W5 = ""  #@param {type:"string"}
ZIP_MC1 = ""  #@param {type:"string"}
INSTALAR_AUSENTES = True  #@param {type:"boolean"}
d = m = resumo = raiz = diagnostico = None''',"e1-config")
    add("markdown","## Entrada e integridade\nO verificador usa apenas a biblioteca padrão até a conclusão da verificação. O manifesto fixado impede importar código alterado. A pasta de extração é nova a cada execução.","e1-integridade")
    add("code",(RAIZ/"scripts/w5e_colab.py").read_text(encoding="utf-8"),"e1-funcoes")
    add("code",'''raiz, mc, integridade = preparar(*escolher(PACOTE_W5, ZIP_MC1))
from IPython.display import display, Image, Markdown
display(integridade)''',"e1-arquivos")
    add("markdown","## Ambiente e controles\nCompare a versão carregada com o perfil. Contagens e identificadores são exatos. A tolerância de 10⁻¹⁰, absoluta e relativa, absorve diferenças de ponto flutuante. Não se comparam bytes das imagens entre sistemas.","e1-ambiente")
    add("code",'''versoes, instalados = perfil(INSTALAR_AUSENTES)
display({"versões carregadas":versoes,"complementos instalados":instalados})''',"e1-perfil")
    add("code",'''d = iniciar(raiz, mc)
import pandas as pd
m = d.m
diagnostico = controles(d)
vistas_ok = []
def vista(nome):
    png = d.view(nome)
    exigir(png.startswith(bytes.fromhex("89504e470d0a1a0a")), "Falha na vista "+nome)
    args = {"alt":"Atlas "+nome} if "alt" in inspect.signature(Image).parameters else {}
    display(Image(data=png, width=810, **args))
    vistas_ok.append(nome)
display(diagnostico)''',"e1-validacao")
    titulos = ["V01 · Atores do domínio","V02 · Estrutura e unidades","V03 · Cronologia de teste da edição histórica",
               "V04 · Canal paralelo","V05 · Raias de atividade","V06 · Relações dirigidas","V07 · Contexto",
               "Contagens por janela e papel","Expectativas e resíduos","Cobertura por canal",
               "Previsões e contraevidências do histórico","Rastreio das respostas no Ledger",
               "Implicações e aplicabilidade","Cenários e sentinelas","Resumo de referência"]
    for t,cel in zip(titulos,[x for x in anterior.cells if x.cell_type=="code"][1:],strict=True):
        add("markdown","### "+t,"guia-"+cel.id)
        add("code",cel.source,cel.id)
    add("code",'''exigir(set(vistas_ok)=={f"V0{i}" for i in range(1,8)}, "Execute as sete vistas.")
comparar(resumo, json.loads((raiz/"logs/cli.json").read_text(encoding="utf-8")))
display(Markdown("**Preparação concluída nesta sessão** · Sete vistas, 132 células de V04 e resumo conferidos. Registre ambiente e versões para avaliação."))''',"e1-final")
    doc = nb.v4.new_notebook(cells=c,metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"colab":{"name":"W5E1_Colab.ipynb"}})
    nb.validate(doc)
    return doc


if __name__ == "__main__":
    nb.write(notebook(),RAIZ/"notebooks/W5E1_Colab.ipynb")
