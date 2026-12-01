# Application de consultation

[`app.py`](app.py) est le même fichier sur les deux VM. Le code Flask contient ses modèles HTML. Gunicorn sert les routes sur le réseau du laboratoire. Le point `/health` vérifie la réponse HTTP de l’application. La route `/urgence` consulte la vue d’urgence et indique le rôle PostgreSQL, l’horodatage de la dernière transaction rejouée et le mode lecture seule sur le réplica.

Les paquets Ubuntu relevés sur les deux VM sont `gunicorn` (20.1.0-6ubuntu0.1), `python3-flask` (3.0.2-1ubuntu1.1) et `python3-psycopg2` (2.9.9-1build1). L’export PDF sur Standby utilisait aussi `python3-reportlab` (4.1.0-4).

L’[exemple d’environnement](clinic-app.env.example) donne les noms de variables attendus par le code et l’[unité systemd](../systemd/common/clinic-app.service). Le service lit `/etc/clinic-app.env` sur la VM. Le port PostgreSQL est 5432 sur l’interface locale. La base `clinic_db` et le compte `clinic_app` doivent exister, avec les droits de consultation nécessaires. Voir le [guide d’export SQL](../docs/export-vm.md).

Les [captures](../evidence/06-emergency-dashboard/) montrent l’application sur le réplica avant et pendant l’arrêt du primaire.
