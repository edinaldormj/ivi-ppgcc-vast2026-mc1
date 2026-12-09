"""Caderno portátil para revisão. Renderiza CSVs reservados já produzidos."""
import argparse
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

INK="#172f3c"
TEAL="#1d706c"
GOLD="#b06331"


def page(pdf,title,subtitle,footer,draw):
    fig=plt.figure(figsize=(11.7,8.3),facecolor="white")
    fig.text(.065,.94,title,fontsize=23,color=INK,weight="bold")
    fig.text(.065,.88,subtitle,fontsize=11,color="#405b66")
    draw(fig)
    fig.text(.065,.045,footer,fontsize=9,color="#405b66")
    pdf.savefig(fig)
    plt.close(fig)


def timeline(fig,events,chosen):
    frame=events.set_index("id").loc[chosen].reset_index()
    n=len(frame)
    ax=fig.add_axes([.065,.13,.87,.69])
    ax.set_xlim(0,1)
    ax.set_ylim(-.55,n-.40)
    ax.axis("off")
    ax.plot([.145,.145],[-.1,n-.95],color="#bacbcf",zorder=0)
    for i,row in enumerate(frame.itertuples()):
        y=n-1-i
        t=pd.Timestamp(row.timestamp)
        ax.text(0,y+.09,t.strftime("%d/%m  %H:%M"),fontsize=11,color=INK)
        ax.scatter([.145],[y+.09],s=62,color=TEAL if row.precision=="mensagem" else GOLD)
        ax.text(.18,y+.14,row.title,fontsize=11,color=INK,weight="bold",va="bottom")
        ax.text(.18,y-.12,f"{row.id}   ·   {row.kind}   ·   {row.actor}   ·   precisão de {row.precision}",
                fontsize=9.2,color="#46616c",va="top")


def render(b,c,d,destination,recipe):
    events=pd.read_csv(b/"eventos.csv")
    antecedents=pd.read_csv(d/"eventos.csv")
    for event_id,label in recipe.get("print_labels",{}).items():
        antecedents.loc[antecedents.id==event_id,"title"]=label
    models=pd.read_csv(c/"modelos.csv")
    with PdfPages(destination) as pdf:
        page(pdf,"A sequência da divulgação","O horário do registro e a natureza da fonte acompanham cada marco.",
             "Q1   ·   Atlas V03   ·   Consulte os ponteiros correspondentes em W3-B/eventos.csv.",
             lambda fig:timeline(fig,events,recipe["print_q1"]))
        def quantities(fig):
            axes=fig.add_axes([.19,.49,.68,.29])
            channels=models[models.field=="channel"]
            pivot=channels.pivot(index="category",columns="window",values="p_period")
            axes.imshow(pivot,cmap="BuGn",vmin=0,vmax=max(.65,pivot.max().max()),aspect="auto")
            axes.set_xticks(range(4),pivot.columns)
            axes.set_yticks(range(len(pivot)),pivot.index)
            for i in range(len(pivot)):
                for j in range(4):
                    v=pivot.iloc[i,j]
                    axes.text(j,i,f"{100*v:.1f}%".replace(".",","),ha="center",va="center",color="white" if v>.53 else INK,fontsize=10)
            axes.set_title("Parcela das mensagens de cada janela",fontsize=13,loc="left")
            selected=channels[channels.category==recipe["print_channel"]].set_index("window").loc[list("ABCD")]
            ax=fig.add_axes([.19,.14,.68,.21])
            x=np.arange(4)
            for i,(key,label,color) in enumerate([("O","Observado",TEAL),("E_ind","Independência","#80a4b2"),
                    ("E_A","Referência A",GOLD),("E_adjusted","A ajustada por agente","#614c78")]):
                ax.bar(x+(i-1.5)*.18,selected[key],.17,label=label,color=color)
            ax.set_xticks(x,list("ABCD"))
            ax.set_ylabel("Mensagens")
            ax.margins(y=.20)
            ax.set_title("Contagem e expectativas · "+recipe["print_channel"],fontsize=13,loc="left")
            ax.legend(ncol=4,loc="upper right",fontsize=8,frameon=False)
            ax.spines[["right","top"]].set_visible(False)
        page(pdf,"Comportamento típico e composição","A: 17/05 a 04/06. Em 05/06, B: 09h–16h59; C: 17h–17h59; D: 18h–18h55.",
             "Q2   ·   Atlas V04   ·   A/B/C/D têm 13/8/1/1 rodadas. Fontes e denominadores em W3-C/modelos.csv.",quantities)
        page(pdf,"Sinais anteriores e respostas observadas","Ocasiões de intervenção documentadas no corpus, com distinção entre regra, relato e ação.",
             "Q3   ·   Atlas V03/V05   ·   Consulte as evidências e alternativas em W3-D/eventos.csv e no Ledger.",
             lambda fig:timeline(fig,antecedents,recipe["print_q3"]))


if __name__=="__main__":
    import json
    parser=argparse.ArgumentParser()
    for key in ("b","c","d","out","recipe"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    render(args.b,args.c,args.d,args.out,json.loads(args.recipe.read_bytes()))
