import sqlite3
import matplotlib.pyplot as plt
from io import BytesIO
import numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, Spacer
from reportlab.lib.styles import getSampleStyleSheet



def generate_raport():
    conn = sqlite3.connect("cereri.db")
    rows = conn.execute("SELECT tip, valoare, bonificatie FROM cereri").fetchall()
    conn.close()

    # [('R', 320000.0, 32.0), ('NR', 850000.0, 0.0), ...]
    total = len(rows)
    tip_r = sum(1 for r in rows if r[0] == "R")
    tip_nr = sum(1 for r in rows if r[0] == "NR")

    fig, ax = plt.subplots()
    ax.pie([tip_r, tip_nr], labels=["Rezidential", "Nerezidential"], autopct = "%1.1f%%")
    ax.set_title("Distributie tip cladire")

    buf1 = BytesIO()
    fig.savefig(buf1, format="png")
    buf1.seek(0)
    plt.close(fig)

    valori = [r[1] for r in rows]
    intervale = [0, 100_000, 300_000, 600_000, 1_000_000, float("inf")]
    etichete = ["<100k", "100k-300k", "300k-600k", "600k-1M", ">1M"]

    conturi, _ = np.histogram(valori, bins = intervale)

    fig, ax = plt.subplots()
    ax.bar(etichete, conturi)
    ax.set_title("Distributie valori impozabile")
    ax.set_ylabel("Numar cereri")

    buf2 = BytesIO()
    fig.savefig(buf2, format = "png")
    buf2.seek(0)
    plt.close(fig)

    cu_bonificatie = sum(1 for r in rows if r[2] > 0)
    fara_bonificatie = sum(1 for r in rows if r[2] == 0)

    fig, ax = plt.subplots()
    ax.pie(
        [cu_bonificatie, fara_bonificatie],
        labels = ["Cu bonificatie", "Fara bonificatie"],
        autopct="%1.1f%%"
    )
    ax.set_title("Bonificatii acordate")

    buf3 = BytesIO()
    fig.savefig(buf3, format = "png")
    buf3.seek(0)
    plt.close(fig)
    buf_pdf = BytesIO()
    doc = SimpleDocTemplate(buf_pdf, pagesize=A4)
    styles = getSampleStyleSheet()
    continut = []

    continut.append(Paragraph("1. Tip cladire", styles["Heading2"]))
    continut.append(Paragraph(
        f"Din totalul de {total} declaratii de impozit depuse, {tip_r} vizeaza "
        f"cladiri rezidentiale ({tip_r / total * 100:.1f}%) si {tip_nr} cladiri "
        f"nerezidentiale ({tip_nr / total * 100:.1f}%).",
        styles["Normal"]
    ))
    continut.append(Spacer(1, 8))
    continut.append(Image(buf1, width=300, height=220))
    continut.append(Spacer(1, 16))

    continut.append(Paragraph("2. Valori impozabile", styles["Heading2"]))
    idx_max = int(np.argmax(conturi))
    continut.append(Paragraph(
        f"Cele mai multe cladiri declarate ({int(conturi[idx_max])}) au valoarea "
        f"impozabila in intervalul {etichete[idx_max]} lei.",
        styles["Normal"]
    ))
    continut.append(Spacer(1, 8))
    continut.append(Image(buf2, width=350, height=220))
    continut.append(Spacer(1, 16))

    continut.append(Paragraph("3. Bonificatii acordate", styles["Heading2"]))
    continut.append(Paragraph(
        f"Din totalul de {total} declaratii, {cu_bonificatie} contribuabili au ales "
        f"plata integrala si au beneficiat de o reducere de 10% din impozit "
        f"({cu_bonificatie / total * 100:.1f}%). Restul de {fara_bonificatie} "
        f"({fara_bonificatie / total * 100:.1f}%) au optat pentru plata in rate.",
        styles["Normal"]
    ))
    continut.append(Spacer(1, 8))
    continut.append(Image(buf3, width=300, height=220))

    doc.build(continut)
    buf_pdf.seek(0)
    return buf_pdf