# Roadmap

**Current position:** the thin version is built. It covers part of Stages 2, 3, 6 and 9 so the project can be shown early. The complaint classifier and theme detector have been added since.

| Stage | Output | Status |
|---|---|---|
| 1. Research and problem definition | Research, problem statement | Built |
| 2. Dataset research and engineering | Generator, PostgreSQL, data dictionary, quality checks | **Thin version built.** Complaint text still to come |
| 3. Exploratory analysis | Headline measures and deadlines in SQL | **Thin version built** |
| 4. Complaint classification | Module A and model card | **Built and tested once.** A second person still has to label 100 complaints |
| 5. Emerging themes | Module B | **Built and tested once.** Failed two of its own targets, so it is an aid and not a stand-alone alarm. A person still has to judge the alarms |
| 6. Root cause investigation | Module C and change proposals | **One investigation built** |
| 7. Escalation risk | Module D and model card | Next |
| 8. Anomaly detection | Module E | Not started |
| 9. Remediation monitoring | Module F | **One fix check built** |
| 10. Explainability and governance | Model cards, bias checks, data protection notes | Not started |
| 11. Dashboard | Application and one Tableau Public view | Not started |
| 12. Testing, docs, deployment | Tests, screenshots, live link | Tests started |

A stage closes when its output has been checked.
