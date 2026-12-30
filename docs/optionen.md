# Optionen-Übersicht: Auswahl, Einstellungen, Automatisierung

Stand: 2026-12-30 · Zum **gemeinsamen Durchgehen** mit dem Nutzer

**Legende:** ✅ = entschieden/aktiv · 💡 = meine Empfehlung · ❓ = offene Entscheidung

---

## 1. Auswahlmöglichkeiten im Wizard (Phase 2, geplant)

| Auswahl | Optionen | Empfehlung / Status |
|---|---|---|
| **Agenten-Typ** | Chat, Tool, Coding, Test/QA-Swarm, Review, Research, Multi-Agent, Always-on-Bot, GitHub-PR-Review | 💡 schrittweise nach Phasenplan; Phase 2 startet mit Coding-/Review-/Research-Agent |
| **Tools** | eigene Python-Funktionen (`@agents.tool`), Built-ins (Websearch, Code-Interpreter, Bildgenerierung), Connectors/MCP | 💡 erst eigene Funktionen, Built-ins bei konkretem Bedarf |
| **Skills** | Projekt-Skills (Dateien im Repo), AI-Registry-Skills | 💡 später, wenn wiederkehrende Aufgaben anfallen |
| **Zielumgebung** | Mac lokal · VPS (`serve`) · Console (`deploy`) · GitHub Actions | ✅ Topologie in `plan.md` Abschnitt 4 festgelegt |
| **Rechte-Preset** | read-only · mit Approvals (`ask`) · auto | 💡 read-only als Default, Approvals für Schreibzugriffe (PR-Reviewer-Muster) |
| **Telemetrie** | Langfuse an/aus | ✅ Langfuse entschieden (Details in `architektur.md` Abschnitt 7) |

## 2. Einstellungsoptionen

### 2.1 Am Agenten (SDK-Parameter)

| Einstellung | Optionen | Empfehlung / Status |
|---|---|---|
| `model` | z. B. `mistral-large-latest` | ✅ large-latest im Phase-1-Agenten |
| `permission_mode` | `auto` · `ask` · `deny` | 💡 `ask` für sensible Tools, sonst `auto` |
| `environment` (Sandbox) | `NoSandbox()` (Default) · lokal · Docker · `MistralSandbox()` | 💡 erst NoSandbox, Sandbox nur wenn der Agent wirklich Shell/Dateien braucht |
| `reasoning_effort`, `temperature`, `max_iterations` | diverse | 💡 zunächst Defaults, nur bei Bedarf justieren |
| `output_type` | Pydantic-Modell für strukturierte Antworten | 💡 beim Review-Agent nutzen (typisiertes Review) |

### 2.2 Projekt-Ebene

| Einstellung | Aktueller Stand | Empfehlung / Status |
|---|---|---|
| Python-Version | 3.12 (`.python-version`) | ✅ gepinnt; 💡 **nicht** auf 3.15 heben – SDK unterstützt laut Doku 3.12–3.14 |
| SDK-Version (`pyproject.toml`) | `mistralai-agents>=1.1.0rc11` | 💡 auf `>=1.2.1,<1.3` umstellen (Doku-Empfehlung für manuelle Installationen; Schutz vor Breaking Changes in Public Preview) ❓ |

### 2.3 GitHub-Repo (`dsactivi-2/MistarlAgents`)

| Einstellung | Aktueller Stand | Empfehlung / Status |
|---|---|---|
| Branch Protection `main` | ✅ aktiv: PR-Pflicht, 0 Approvals, kein Force-Push, kein Löschen, gilt für Admins | ✅ entschieden (2026-12-30) |
| Repo-Sichtbarkeit | **öffentlich** | ❓ 💡 auf **privat** umstellen erwägen – persönliches Experimentier-Repo, Code wäre sonst für alle sichtbar |
| Renovate (Dependency-Bot) | ✅ deaktiviert (Onboarding-PR #1 geschlossen) | 💡 vorerst aus lassen; bei Bedarf mit `renovate.json` reaktivieren, die Python-Updates ignoriert und die SDK pinnt |

## 3. Automatisierungsoptionen

| Option | Was sie tut | Empfehlung | Status |
|---|---|---|---|
| **CI-Checks bei PRs** | GitHub Action prüft jeden PR automatisch (Syntax-/Import-Check von `main.py`) | 💡 früh einrichten (Phase 2) – fängt Fehler vor dem Merge ab | ❓ |
| **Pre-commit Hooks** | lokale Prüfungen vor jedem Commit (z. B. Secrets-Scan, Formatierung) | 💡 empfehlen – verhindert z. B. versehentliche `.env`-Commits | ❓ |
| **Renovate** | automatische Dependency-Update-PRs | vorerst aus; nur mit Schutz-Config wieder an (siehe 2.3) | ✅ aus |
| **PR-Review-Agent** | Agent reviewed Pull Requests (GitHub Action) | Phase 4, nach offiziellem Muster (read-only, keine Secrets im PR-Code) | ❓ |
| **Auto-Fix/Auto-Merge für PRs** | Assistent beobachtet PRs und behebt Fehler selbstständig | ❓ optional später; nur mit klaren Leitplanken | ❓ |
| **Geplante Läufe (Cron)** | Always-on-Bot zu festen Zeiten; Workflows-SDK mit Schedules | Phase 4 | ❓ |

## 4. Offene Entscheidungen – Vorschlag für unser Durchgehen

1. **Repo auf privat umstellen?** 💡 Empfehlung: ja (persönliches Projekt).
2. **SDK-Pinning auf `>=1.2.1,<1.3` umstellen?** 💡 Empfehlung: ja (Public Preview).
3. **CI-Check bei PRs einrichten?** 💡 Empfehlung: ja, kleiner Syntax-/Import-Check in Phase 2.
4. **Pre-commit Hooks einrichten?** 💡 Empfehlung: ja (Secrets-Schutz).
5. **Renovate mit Schutz-Config reaktivieren?** 💡 Empfehlung: nein, vorerst aus.
6. **Auto-Fix/Auto-Merge nutzen?** 💡 Empfehlung: später, erst wenn der Workflow sitzt.

---

*Quellen: docs.mistral.ai (Quickstart, Run Modes, Observability, PR-Reviewer – Abruf 2026-12-30),
GitHub-Doku zu Branch Protection. Alle „💡"-Punkte sind Empfehlungen, keine umgesetzt Fakten.*
