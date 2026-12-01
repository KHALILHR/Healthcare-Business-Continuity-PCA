
#!/usr/bin/env python3

import os
import socket
import tempfile
import psycopg2

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

OUTPUT_DIR = Path("/var/lib/clinic-emergency")
OUTPUT_FILE = OUTPUT_DIR / "kit-urgence.pdf"

# Connexion locale en lecture seule
with closing(psycopg2.connect(
    dbname="clinic_db",
    user="clinic_app",
    password=os.environ["DB_PASSWORD"],
    host="127.0.0.1",
    port=5432,
    connect_timeout=3,
    options="-c statement_timeout=5000"
)) as conn:

    conn.set_session(
        readonly=True,
        isolation_level="REPEATABLE READ"
    )

    with conn.cursor() as cur:

        cur.execute("""
            SELECT pg_is_in_recovery(),
                   pg_last_xact_replay_timestamp()
        """)

        recovery, replay_time = cur.fetchone()

        cur.execute("""
            SELECT id, nom, prenom,
                   date_naissance,
                   traitements_en_cours,
                   allergies
            FROM vue_dossier_urgence
            ORDER BY id
        """)

        patients = cur.fetchall()

role = "STANDBY" if recovery else "PRIMARY"

timestamp = datetime.now(timezone.utc).strftime(
    "%Y-%m-%d %H:%M:%S UTC"
)

replay_timestamp = (
    replay_time.astimezone(timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S UTC"
    )
    if replay_time else "Non disponible"
)

styles = getSampleStyleSheet()

styles["Normal"].fontSize = 9
styles["Normal"].leading = 12
styles["BodyText"].fontSize = 9

elements = []

elements.append(
    Paragraph("CLINIQUE LES OLIVIERS", styles["Title"])
)

elements.append(
    Paragraph(
        "KIT DE CONSULTATION MEDICALE D'URGENCE",
        styles["Heading2"]
    )
)

elements.append(
    Paragraph(
        "Plan de continuite d'activite - ISO 22301:2019",
        styles["Normal"]
    )
)

elements.append(Spacer(1, 12))

metadata = [
    f"Date de generation : {timestamp}",
    f"Serveur source : {socket.gethostname()}",
    f"Role PostgreSQL : {role}",
    f"Nombre de patients : {len(patients)}",
    "Classification : CONFIDENTIEL - DONNEES FICTIVES"
]

if recovery:
    metadata.append(
        f"Derniere transaction rejouee : {replay_timestamp}"
    )

for line in metadata:
    elements.append(
        Paragraph(escape(line), styles["Normal"])
    )

elements.append(Spacer(1, 12))

elements.append(
    Paragraph(
        "<b>ATTENTION :</b> Ce document est une copie "
        "des informations disponibles au moment de "
        "l'export. Il ne garantit pas leur actualite.",
        styles["BodyText"]
    )
)

elements.append(Spacer(1, 12))

# Construction du tableau medical
table_data = [[
    "ID",
    "Nom",
    "Prenom",
    "Naissance",
    "Traitements en cours",
    "Allergies"
]]

for patient in patients:

    table_data.append([
        Paragraph(
            escape(str(value)) if value is not None
            else "Non renseigne",
            styles["Normal"]
        )
        for value in patient
    ])

table = Table(
    table_data,
    colWidths=[40, 140, 95, 90, 180, 205],
    repeatRows=1
)

commands = [
    ("BACKGROUND", (0, 0), (-1, 0),
     colors.HexColor("#0f172a")),

    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

    ("FONTSIZE", (0, 0), (-1, 0), 9),

    ("VALIGN", (0, 0), (-1, -1), "TOP"),

    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),

    ("TOPPADDING", (0, 0), (-1, -1), 8),

    ("GRID", (0, 0), (-1, -1),
     0.4, colors.HexColor("#cbd5e1")),

    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
     [colors.white, colors.HexColor("#f1f5f9")])
]

# Mise en evidence des informations allergiques
for index, patient in enumerate(patients, start=1):

    allergie = patient[5] or "Allergies non renseignees"

    if allergie == "Aucune allergie connue":
        continue

    if allergie == "Allergies non renseignees":

        commands.append((
            "BACKGROUND",
            (5, index),
            (5, index),
            colors.HexColor("#fef3c7")
        ))

    else:

        commands.append((
            "BACKGROUND",
            (5, index),
            (5, index),
            colors.HexColor("#fee2e2")
        ))

table.setStyle(TableStyle(commands))

elements.append(table)

elements.append(Spacer(1, 16))

elements.append(
    Paragraph(
        "Consignes en mode degrade",
        styles["Heading2"]
    )
)

instructions = [
    "Verifier l'identite du patient avant consultation.",
    "Verifier la date et l'heure de generation du document.",
    "Signaler toute information manquante ou incertaine.",
    "Tracer les nouvelles informations sur les fiches papier.",
    "Reintegrer les informations apres validation "
    "du retour a la normale.",
    "Proteger les documents papier contre les acces "
    "non autorises."
]

for index, instruction in enumerate(instructions, start=1):

    elements.append(
        Paragraph(
            f"{index}. {escape(instruction)}",
            styles["Normal"]
        )
    )

elements.append(Spacer(1, 12))

elements.append(
    Paragraph(
        "<b>DONNEES EXCLUSIVEMENT FICTIVES.</b> "
        "Document destine a une demonstration academique. "
        "Ne pas utiliser pour une decision medicale reelle.",
        styles["Normal"]
    )
)

# Pied de page
def footer(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 8)

    canvas.drawString(
        36, 20,
        "CONFIDENTIEL - Clinique Les Oliviers"
    )

    canvas.drawRightString(
        landscape(A4)[0] - 36,
        20,
        f"Page {doc.page}"
    )

    canvas.restoreState()


# Generation atomique du document
# L'ancien PDF reste disponible si le nouvel export echoue.

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

fd, temp_name = tempfile.mkstemp(
    prefix=".kit-urgence-",
    suffix=".pdf",
    dir=OUTPUT_DIR
)

os.close(fd)

try:

    document = SimpleDocTemplate(
        temp_name,
        pagesize=landscape(A4),
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
        title="Clinique Les Oliviers - Kit urgence"
    )

    document.build(
        elements,
        onFirstPage=footer,
        onLaterPages=footer
    )

    os.chmod(temp_name, 0o600)

    os.replace(temp_name, OUTPUT_FILE)

finally:

    if os.path.exists(temp_name):
        os.unlink(temp_name)

print("========================================")
print("CLINIC PCA - EMERGENCY PDF EXPORT")
print(f"Server: {socket.gethostname()}")
print(f"PostgreSQL role: {role}")
print(f"Date: {timestamp}")
print(f"Patients exported: {len(patients)}")
print(f"PDF: {OUTPUT_FILE}")
print("EXPORT COMPLETED SUCCESSFULLY")
print("========================================")
