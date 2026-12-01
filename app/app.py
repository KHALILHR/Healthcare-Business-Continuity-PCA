
import os
import socket
import psycopg2

from flask import Flask, render_template_string, request
from datetime import datetime, timezone
from contextlib import closing

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Clinic PCA Dashboard</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
            margin: 40px;
        }

        .header {
            background: #0f172a;
            color: white;
            padding: 25px;
            border-radius: 10px;
        }

        .cards {
            display: flex;
            gap: 20px;
            margin: 25px 0;
        }

        .card {
            background: white;
            padding: 25px;
            flex: 1;
            border-radius: 10px;
        }

        .online {
            color: #16a34a;
            font-weight: bold;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
        }

        th, td {
            padding: 14px;
            border-bottom: 1px solid #ddd;
            text-align: left;
        }

        th {
            background: #1e293b;
            color: white;
        }
    </style>
</head>
<body>

<div class="header">
    <h1>Clinic - Plan de continuite</h1>
    <p>Projet PCA / ISO 22301:2019</p>
    <p>Serveur : {{ hostname }}</p>
    <p>Role PostgreSQL : {{ role }}</p>
    <p>Base de donnees : OPERATIONNELLE</p>
<p>
    <a href="/urgence"
       style="color:white; font-weight:bold;">
        Consulter les dossiers médicaux d'urgence
    </a>
</p>
</div>

<div class="cards">
    <div class="card">
        <h2>{{ patients|length }}</h2>
        Patients
    </div>

    <div class="card">
        <h2>{{ medecins }}</h2>
        Medecins
    </div>

    <div class="card">
        <h2>{{ rendez_vous }}</h2>
        Rendez-vous
    </div>
</div>

<h2>Liste des patients</h2>

<table>
    <tr>
        <th>ID</th>
        <th>Nom</th>
        <th>Prenom</th>
        <th>Date de naissance</th>
    </tr>

    {% for patient in patients %}
    <tr>
        {% for value in patient %}
        <td>{{ value }}</td>
        {% endfor %}
    </tr>
    {% endfor %}
</table>

</body>
</html>
"""


@app.route("/")
def dashboard():
    try:
        with closing(psycopg2.connect(
            dbname="clinic_db",
            user="clinic_app",
            password=os.environ["DB_PASSWORD"],
            host="127.0.0.1",
            port=5432,
            connect_timeout=3
        )) as conn:

            conn.set_session(readonly=True)

            with conn.cursor() as cur:

                cur.execute(
                    "SELECT pg_is_in_recovery()"
                )

                recovery = cur.fetchone()[0]
                role = "STANDBY" if recovery else "PRIMARY"

                cur.execute("""
                    SELECT id, nom, prenom, date_naissance
                    FROM patients ORDER BY id
                """)

                patients = cur.fetchall()

                cur.execute("SELECT COUNT(*) FROM medecins")
                medecins = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM rendez_vous")
                rendez_vous = cur.fetchone()[0]

        return render_template_string(
            HTML,
            hostname=socket.gethostname(),
            role=role,
            patients=patients,
            medecins=medecins,
            rendez_vous=rendez_vous
        )

    except Exception:
        app.logger.exception("Database unavailable")
        return "Service clinique indisponible", 503


@app.route("/health")
def health():
    response = dashboard()

    if isinstance(response, tuple):
        return "DATABASE DOWN", 503

    return "OK", 200

# ==================================================
# CONSULTATION MEDICALE D'URGENCE - ISO 22301
# ==================================================

URGENCE_HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1">

    <title>Clinique Les Oliviers - Urgence</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
            margin: 30px;
        }

        .header {
            background: #0f172a;
            color: white;
            padding: 30px;
            border-radius: 12px;
        }

        .badge {
            display: inline-block;
            padding: 8px 14px;
            border-radius: 5px;
            font-weight: bold;
            margin-right: 8px;
        }

        .normal {
            background: #dcfce7;
            color: #166534;
        }

        .degrade {
            background: #fef3c7;
            color: #92400e;
        }

        .readonly {
            background: #dbeafe;
            color: #1e40af;
        }

        .cards {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin: 25px 0;
        }

        .card {
            background: white;
            padding: 20px;
            border-radius: 10px;
        }

        .card h2 {
            margin: 0 0 10px;
            font-size: 32px;
        }

        .search {
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin: 25px 0;
        }

        input {
            width: 70%;
            padding: 12px;
            border: 1px solid #cbd5e1;
            border-radius: 5px;
        }

        button, .btn {
            display: inline-block;
            background: #1e293b;
            color: white;
            border: none;
            padding: 12px 18px;
            border-radius: 5px;
            text-decoration: none;
            cursor: pointer;
        }

        .table-container {
            overflow-x: auto;
            border-radius: 10px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            background: white;
        }

        th, td {
            padding: 15px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }

        th {
            background: #1e293b;
            color: white;
        }

        tr:hover {
            background: #f8fafc;
        }

        .allergie {
            color: #b91c1c;
            font-weight: bold;
        }

        .inconnue {
            color: #b45309;
            font-weight: bold;
        }

        .aucune {
            color: #475569;
        }

        .notice {
            background: #fef3c7;
            color: #92400e;
            padding: 15px;
            border-radius: 8px;
            margin-top: 20px;
        }

        .footer {
            margin-top: 30px;
            color: #64748b;
            font-size: 13px;
        }

        @media (max-width: 700px) {
            body {
                margin: 12px;
            }

            .cards {
                grid-template-columns: 1fr;
            }

            input {
                width: 100%;
                margin-bottom: 10px;
            }
        }
    </style>
</head>

<body>

<div class="header">

    <h1>Clinique Les Oliviers</h1>

    <h2>Consultation médicale d'urgence</h2>

    <p>Projet PCA - ISO 22301:2019</p>

    {% if recovery %}
        <span class="badge degrade">
            MODE SECOURS - REPLICA
        </span>
    {% else %}
        <span class="badge normal">
            MODE NORMAL
        </span>
    {% endif %}

    <span class="badge readonly">
        LECTURE SEULE
    </span>

    <p>Serveur : {{ hostname }}</p>

    <p>Role PostgreSQL : {{ role }}</p>

    <p>Base de données : OPÉRATIONNELLE</p>

    <p>Consultation UTC : {{ timestamp }}</p>

    {% if recovery %}
        <p>Dernière transaction rejouée (UTC) :
           {{ replay_timestamp }}</p>
    {% endif %}

    <a href="/" class="btn">
        Retour au tableau de bord
    </a>

</div>

{% if recovery %}
<div class="notice">
    Vous consultez le réplica de secours.
    Les informations peuvent être moins récentes
    que celles du serveur principal.
    Aucune modification n'est autorisée.
</div>
{% endif %}

<div class="cards">

    <div class="card">
        <h2>{{ total_patients }}</h2>
        Patients
    </div>

    <div class="card">
        <h2>{{ total_traitements }}</h2>
        Traitements en cours
    </div>

    <div class="card">
        <h2>{{ total_allergiques }}</h2>
        Patients avec allergies déclarées
    </div>

</div>

<div class="search">

    <form method="GET" action="/urgence">

        <input type="text"
               name="q"
               maxlength="100"
               value="{{ q }}"
               placeholder="Rechercher par nom, prénom ou ID">

        <button type="submit">
            Rechercher
        </button>

        <a href="/urgence" class="btn">
            Réinitialiser
        </a>

    </form>

</div>

<h2>Dossiers médicaux</h2>

<p>{{ patients|length }} dossier(s) trouvé(s)</p>

<div class="table-container">

<table>

    <thead>
        <tr>
            <th>ID</th>
            <th>Nom</th>
            <th>Prénom</th>
            <th>Date de naissance</th>
            <th>Traitements en cours</th>
            <th>Allergies</th>
        </tr>
    </thead>

    <tbody>

    {% for patient in patients %}

        <tr>
            <td>{{ patient[0] }}</td>
            <td>{{ patient[1] }}</td>
            <td>{{ patient[2] }}</td>
            <td>{{ patient[3] or "Non renseignée" }}</td>
            <td>{{ patient[4] }}</td>

            {% if patient[5] == "Aucune allergie connue" %}

                <td class="aucune">{{ patient[5] }}</td>

            {% elif patient[5] == "Allergies non renseignees" %}

                <td class="inconnue">{{ patient[5] }}</td>

            {% else %}

                <td class="allergie">{{ patient[5] }}</td>

            {% endif %}

        </tr>

    {% else %}

        <tr>
            <td colspan="6">Aucun patient trouvé.</td>
        </tr>

    {% endfor %}

    </tbody>

</table>

</div>

<div class="notice">

    <strong>CONFIDENTIEL - CONSULTATION D'URGENCE</strong>

    <p>
        Données fictives utilisées exclusivement
        dans le cadre d'un laboratoire académique.
    </p>

    <p>
        Une allergie non renseignée ne signifie pas
        une absence d'allergie.
    </p>

</div>

<div class="footer">
    Clinique Les Oliviers - Projet PCA / ISO 22301:2019
</div>

</body>
</html>
"""


@app.route("/urgence", methods=["GET"])
def urgence():

    q = request.args.get("q", "").strip()[:100]

    headers = {
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer"
    }

    try:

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
                    SELECT
                        pg_is_in_recovery(),
                        pg_last_xact_replay_timestamp()
                """)

                recovery, replay_time = cur.fetchone()

                role = "STANDBY" if recovery else "PRIMARY"

                cur.execute("""
                    SELECT COUNT(*) FROM patients
                """)

                total_patients = cur.fetchone()[0]

                cur.execute("""
                    SELECT COUNT(*)
                    FROM traitements
                    WHERE statut = 'en_cours'
                """)

                total_traitements = cur.fetchone()[0]

                cur.execute("""
                    SELECT COUNT(DISTINCT patient_id)
                    FROM allergies
                    WHERE statut = 'declaree'
                """)

                total_allergiques = cur.fetchone()[0]

                if q:

                    cur.execute("""
                        SELECT
                            id,
                            nom,
                            prenom,
                            date_naissance,
                            traitements_en_cours,
                            allergies
                        FROM vue_dossier_urgence
                        WHERE STRPOS(
                            LOWER(nom || ' ' || prenom),
                            LOWER(%s)
                        ) > 0
                        OR STRPOS(
                            LOWER(prenom || ' ' || nom),
                            LOWER(%s)
                        ) > 0
                        OR id::text = %s
                        ORDER BY id
                    """, (q, q, q))

                else:

                    cur.execute("""
                        SELECT
                            id,
                            nom,
                            prenom,
                            date_naissance,
                            traitements_en_cours,
                            allergies
                        FROM vue_dossier_urgence
                        ORDER BY id
                    """)

                patients = cur.fetchall()

        timestamp = datetime.now(timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )

        replay_timestamp = (
            replay_time.astimezone(timezone.utc).strftime(
                "%Y-%m-%d %H:%M:%S UTC"
            )
            if replay_time else "Non disponible"
        )

        return render_template_string(
            URGENCE_HTML,
            hostname=socket.gethostname(),
            role=role,
            recovery=recovery,
            patients=patients,
            total_patients=total_patients,
            total_traitements=total_traitements,
            total_allergiques=total_allergiques,
            timestamp=timestamp,
            replay_timestamp=replay_timestamp,
            q=q
        ), 200, headers

    except Exception:

        app.logger.exception(
            "Emergency consultation unavailable"
        )

        return (
            "Consultation médicale indisponible. "
            "Veuillez utiliser le kit papier d'urgence.",
            503,
            headers
        )
