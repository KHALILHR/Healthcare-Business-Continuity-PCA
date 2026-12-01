# Healthcare Business Continuity & Disaster Recovery

P2.2 is a cybersecurity engineering project for **Clinique Les Oliviers**, a fictional healthcare organization. The project combines a business continuity plan (PCA, from the French *plan de continuité d’activité*) with a two VM lab that keeps emergency medical information available during an outage. The lab uses synthetic records.

## Project overview

- **Normal operation.** The primary server hosts PostgreSQL and the Flask consultation app. Its standby receives changes through asynchronous streaming replication over TLS.
- **Degraded operation.** When the primary is unavailable, staff can consult the standby in read-only mode while PostgreSQL stays in recovery.
- **Offline continuity.** When both VMs are unavailable, staff use a previously transferred PDF snapshot on the Windows workstation and document new activity on paper.

The project also exercises database backup and an isolated restore, manual and semi-automated failover, and emergency PDF generation. Promotion is a separate recovery procedure. The degraded consultation exercise kept the standby unpromoted.

## Standards used in the project

| Reference | Project application |
| --- | --- |
| ISO 22301:2019, clauses 8.3 and 8.4 | Selection of continuity strategies, crisis response, alerting, continuity procedures and recovery |
| ISO 22313:2020 | Guidance for applying business continuity practices |
| ISO 22320:2018 | Roles, coordination and communication during incidents |

## Architecture

![Architecture of the P2.2 lab, from primary and standby consultation to a local offline PDF](docs/architecture.png)

The primary scheduled database backups with SHA-256 verification. The standby scheduled the emergency PDF export every 15 minutes. Transfer of the PDF to Windows was manual.

| Component | Technology |
| --- | --- |
| Virtualization and OS | VMware Workstation, Ubuntu Server 24.04 LTS |
| Database | PostgreSQL 16 |
| Web app | Python, Flask, Gunicorn |
| Automation | Bash, systemd |
| Network controls | UFW, OpenSSH, TLS for replication |
| Documentation and exports | LaTeX project report, ReportLab emergency PDF |

## Experimental results

| Lab observation | Result | Measurement scope |
| --- | ---: | --- |
| Manual failover | 455.17 s | Timed scenario including operator checks |
| Semi-automated failover | 19 s | Execution time reported by the script |
| Degraded consultation | 180.21 s | Exercise with the standby already reachable |
| Offline consultation | 140.37 s | Exercise opening and checking the local PDF |
| Isolated PostgreSQL restore | 0.062 s | `pg_restore` command on the initial small dataset |
| WAL replay backlog | 0 bytes | One observation during final replication verification |

These values have different scopes. A zero backlog at one observation does not establish a zero recovery point objective. See the [test record](tests/README.md) for the source of each number and the [evidence index](evidence/README.md) for screenshots from the original lab.

## Academic deliverables

| Deliverable | French artifact |
| --- | --- |
| L1 · Continuity strategies | [Note de stratégies](docs/deliverables/L1_Strategies_continuite_P2.2.pdf) |
| L2 · Continuity plan | [Plan et procédures PCA](docs/deliverables/L2_PCA_procedures_P2.2.pdf) |
| L3 · Operational tools | [Fiches réflexes et formulaires](docs/deliverables/L3_Outils_operationnels_P2.2.pdf) |
| L4 · Defense presentation | [Soutenance, 12 slides](docs/deliverables/L4_Soutenance_P2.2_PCA_Clinique_Les_Oliviers.pptx) |
| LT · Technical record | [Index de la maquette et des preuves](docs/LT-maquette-technique.md) |
| Project report | [Rapport académique, copie expurgée](docs/deliverables/P2.2_Rapport_TEKUP_expurge.pdf) |

## Repository map

| Folder | Contents |
| --- | --- |
| [`app/`](app/) | Original Flask app, lab dependencies and environment example |
| [`database/`](database/) | Read-only SQL adapted from the demo and schema inventory |
| [`replication/`](replication/) | Original PostgreSQL configuration and an example for the standby connection |
| [`scripts/`](scripts/) | Original backup, failover and PDF export scripts plus the demo guide |
| [`systemd/`](systemd/) | Original service and timer units |
| [`security/`](security/) | Original lab Netplan, UFW and SSH settings |
| [`docs/`](docs/) | Architecture, French deliverables and VM export steps |
| [`evidence/`](evidence/) | Selected original lab screenshots with figure references and hashes |
| [`tests/`](tests/) | Documented tests, their measurement scope and remaining exercises |

The [VM source manifest](docs/inventaire-sources-vm.csv) records the guest path and SHA-256 for each of the 21 original source and configuration files recovered from the two VM disks. The [LT index](docs/LT-maquette-technique.md) identifies the original evidence and the reconstructed examples. The original database initialization SQL and grants are still missing. The [VM export guide](docs/export-vm.md) explains how to obtain a schema only export if the original SQL is unavailable.

## Limitations

Both VMs shared one physical host. Asynchronous replication can lose writes during an outage. The offline PDF reflects the last export actually transferred to Windows. The lab exercised the IT outage scenario. Power loss, staffing shortage and building unavailability have written procedures that still need to be exercised.

This is an academic proof of concept. The repository is a record of the project and its measured exercises.

## Authors

**Khalil Hnich** and **Houssem Ben Khammou**  
TEK-UP University · Cybersecurity Engineering · 5 ING SSIR-B · 2026–2027
