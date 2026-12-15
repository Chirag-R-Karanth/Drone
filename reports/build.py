"""Typeset the project Markdown reports as a single review document."""
from pathlib import Path
import re
import textwrap
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

base = Path(__file__).resolve().parent
ink,teal,red = "#112740","#006b68","#ba4925"


def page(number,title):
    fig = plt.figure(figsize=(8.27,11.69))
    fig.text(.08,.943,"UNO R3     /     QUADCOPTER                                         ENGINEERING REVIEW",color=teal,weight="bold",fontsize=10)
    fig.text(.08,.88,title,fontsize=19,weight="bold",color=ink)
    fig.text(.08,.042,"DESIGN STUDY     /     NO FLIGHT DATA",fontsize=8,color=red,weight="bold")
    fig.text(.89,.042,f"{number:02}",fontsize=9,color=ink)
    return fig


def clean(s):
    return re.sub(r"\[([^\]]+)\]\([^)]+\)",r"\1",s).replace("**","")


with PdfPages(base/"engineering.pdf") as pdf:
    files = [base/"README.md"]+sorted(base.glob("0*.md"))
    for n,file in enumerate(files,1):
        lines = file.read_text(encoding="utf8").splitlines()
        fig = page(n,lines[0][2:].replace("Engineering report | ",""))
        y = .835
        for raw in lines[1:]:
            if raw.startswith(("[Download", "|---","Run python reports")):
                continue
            if not raw:
                y -= .009
                continue
            heading = raw.startswith("## ")
            table = raw.startswith("|")
            row = clean(raw.strip("# "))
            if table:
                row = "    /    ".join(c.strip() for c in row.strip("|").split("|"))
            for line in textwrap.wrap(row, 67 if heading else 89):
                fig.text(.08,y,line,fontsize=12 if heading else 9.7,
                         weight="bold" if heading else "normal",
                         color=teal if heading or table else ink)
                y -= .023 if heading else .016
            y -= .004
        print(file.name,round(y,3))
        assert y>.052
        if n==1 and y>.36:
            runs = np.loadtxt(base/"data/trials.csv",delimiter=",")
            ax = fig.add_axes([.15,.13,.73,.18])
            for j,label,c in [(1,"Complementary",ink),(2,"Kalman",red)]:
                ax.plot(runs[:,0],runs[:,j],".-",lw=1,color=c,label=label)
            ax.set(xlabel="Trial seed",ylabel="Roll RMSE (deg)")
            ax.legend(frameon=False,ncol=2,fontsize=8)
            ax.grid(alpha=.15)
        pdf.savefig(fig)
        plt.close(fig)
    fig = page(7,"Appendix   /   Roll loop response")
    ax = fig.add_axes([.09,.15,.82,.68])
    ax.imshow(plt.imread(base/"data/control.png"))
    ax.axis("off")
    fig.text(.10,.1,"Continuous model. Red crosses mark nominal closed-loop poles.",color=ink)
    pdf.savefig(fig)
    plt.close(fig)
