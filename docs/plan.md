# Plandokumentation: Mistral-Agents-Projekt „The One"

Stand: 2026-12-30 · SDK: `mistralai-agents` 1.2.1 (installiert) · Status: **Phase 1 umgesetzt**

## 1. Zielbild

Auf Basis des installierten Agents SDK sollen schrittweise folgende Agenten-Typen
entstehen (Priorität in dieser Reihenfolge besprochen):

1. Chat-Agent im Terminal
2. Tool-Agent (eigene Python-Funktionen als Tools)
3. Coding-Agent (mit Sandbox: Dateien editieren, Shell, Tests)
4. Test-Agent / QA-Swarm (mehrere Agenten testen Software, ggf. gegenseitig)
5. Review-Agent (Code-Reviews)
6. Research-Agent (Websearch/Connectors)
7. Multi-Agent-System (Subagents, Aufgaben zerlegen)
8. Always-on-Bot (produktiv via `agents serve`/`agents deploy`)
9. GitHub-Agent: **PR-Reviews via GitHub Actions** (Scope am 2026-12-30 festgelegt)

## 2. Leitentscheidungen (mit Nutzer am 2026-12-30 abgestimmt)

- **Phasenweise vorgehen**, nicht alle neun Typen auf einmal (Risiko: Public Preview).
- **Ein modulares Fundament** (eine SDK-Basis), darauf aufbauend die Agenten –
  keine neun isolierten Projekte.
- **Pro-Repo-Varianten als Konfiguration**, nicht als kopierte Codebasen:
  Repo-Besonderheiten (Instructions, Tools, Rechte) werden je Repo konfiguriert.
- **GitHub-Agent = PR-Review via Actions**, orientiert am offiziellen Mistral-Beispiel
  (read-only, PR-Code ohne Secrets, Approval-Policy, Timeout).
- **Deployment-Topologie aus drei Umgebungen** (2026-12-30 festgelegt): Mistral Console
  (Managed Agents), Mac und VPS – Details in Abschnitt 4.
- **Scaffold-Prinzip** (2026-12-30): Agenten als Templates mit ausfüllbarer Konfiguration
  (`config/`); `scripts/bootstrap.py` prüft Voraussetzungen und Abhängigkeiten und
  installiert Fehlendes nur nach ausdrücklicher Bestätigung (Dry-Run als Standard).
- **Telemetrie = Langfuse** (2026-12-30 entschieden): OpenTelemetry-nativ, Cloud
  kostenlos oder self-hosted. Mistral-eigene Studio-Traces sind laut Doku nur im
  Enterprise-Tier verfügbar und daher nicht Standard.
- **Interaktiver Wizard** (2026-12-30 konzipiert, Details in `architektur.md` Abschnitt 8):
  ein Befehl, Auswahl von Agent/Tools/Skills/Zielumgebung, Zusammenfassung zur
  Bestätigung, dann Generierung und Installation. Umfang: Grundkonzept, Sicherheit &
  Validierung, Secrets & Rechte-Presets, Update-Modus. Bewusst nicht eingeplant:
  Test-Grundgerüst und nicht-interaktiver Modus (vom Nutzer abgewählt).
- **Kostenpflichtige Schritte** (echte API-Nutzung in Produktion, `serve`/`deploy`)
  nur nach **gesonderter Freigabe**.

## 3. Phasenplan

| Phase | Inhalt | Betriebsart | Kosten | Status |
|---|---|---|---|---|
| 1 – Fundament | Projektstruktur, Chat-/Tool-Agent in `main.py`, Doku (Plan, Architektur, Runbook) | lokal im Prozess (Mac) | keine Infrastruktur | **umgesetzt** |
| 2 – Lokale Agenten + Scaffold | Coding-, Test-, Review-, Research-Agent mit Sandbox; Agenten-Templates + `config/`; interaktiver Wizard `scripts/bootstrap.py` (Auswahl Agent/Tools/Skills/Umgebung, Bestätigung, Abhängigkeits-Check + Installation); Langfuse-Telemetrie | lokal (Mac) | keine Infrastruktur (Langfuse Cloud mit kostenlosem Einstieg) | offen |
| 3 – Multi-Agent | Subagents, QA-Swarm-Konzept | lokal (Mac) | keine Infrastruktur | offen |
| 4 – Produktion | Always-on-Bot, Research-Agent u. a. auf VPS/Console gemäß Topologie (Abschnitt 4), GitHub-Action-PR-Reviewer | `serve` (VPS/Mac) / `deploy` (Console) / GitHub Actions | **API-Kosten, gesonderte Freigabe** | offen |

## 4. Deployment-Topologie (festgelegt 2026-12-30)

Die Agenten laufen verteilt auf **drei Umgebungen** plus einem Sonderfall:

| Agent | Umgebung | Modus |
|---|---|---|
| Chat-Agent, Tool-Agent, Coding-Agent | **Mac** | lokal im Prozess (`agent.run()`, `agents chat`) |
| Always-on-Bot, Research-Agent | **VPS** | self-hosted (`agents serve`, Worker auf dem VPS) |
| Test-Agent / QA-Swarm | **VPS oder Mac** | `serve` bzw. lokal, isoliert in Docker-Sandboxes |
| Review-Agent (PR-Reviews) | **GitHub Actions** (offizielles Muster) *oder* Console via Webhook – noch offen | GitHub Runner bzw. `deploy` |
| Weitere Bots ohne eigenen Infra-Bedarf | **Mistral Console** | Mistral-managed (`agents deploy`) |

### Mistral Managed Agents (Console) – Vertiefung

- **Was:** Mistral hostet den Agenten komplett (`agents deploy`): baut das Projekt aus
  einem GitHub-Repo (Dockerfile), hält es am Laufen, Sessions sind durable und
  überleben Neustarts. Verwaltungs-URL vom Nutzer genannt:
  https://console.mistral.ai/managed-agents
- **Voraussetzungen (offizielle Doku):** Mistral CLI; Agent mit explizitem `name=`;
  GitHub-Repository + verbundener GitHub-Connector in Mistral Studio; `MISTRAL_API_KEY`
  mit Workspace-Rolle mit Workflows-Zugriff (z. B. Developer/Workspace Contributor);
  für `MistralSandbox` zusätzlich die Rolle `cloud_user`.
- **Datenlage:** Bei `deploy` laufen Code und Tool-Ausführung auf Mistral-Infrastruktur –
  bei sensiblen Daten stattdessen VPS (`serve`) wählen.
- **Kosten:** Modell-Aufrufe sind abrechnungspflichtig → produktive Nutzung nur nach
  gesonderter Freigabe.
- **Doku:** https://docs.mistral.ai/studio/agents/learn/where-it-runs/deploy

### Sonderfall GitHub Actions

Das offizielle PR-Reviewer-Beispiel läuft **auf GitHub-eigenen Runnern** (Code in
`.github/scripts/`, Workflows in `.github/workflows/`, `MISTRAL_API_KEY` als Repo-Secret) –
nicht auf Console, Mac oder VPS. Quelle:
https://docs.mistral.ai/studio/agents/examples/pr-reviewer

## 5. Risiken und offene Punkte

- **Public Preview:** Managed Agents und Agents SDK sind laut Doku in Public Preview;
  API, Verhalten und Limits können sich ändern. Versionen pinnen und Migrationsguides
  beachten (offizieller Guide 1.1 → 1.2 vorhanden).
- **Version-Pinning:** `pyproject.toml` verlangt aktuell `mistralai-agents>=1.1.0rc11`.
  Die Doku empfiehlt für manuelle Installationen `uv add "mistralai-agents>=1.2.1,<1.3"`.
  Empfehlung: bei Gelegenheit auf diesen Bereich umstellen (nicht Teil dieses Commits).
- **VPS-Spezifikationen unbekannt** (OS, Docker?, Ressourcen) – vor Phase 4 zu klären;
  beeinflusst das Runbook für `agents serve` auf dem VPS.
- **Langfuse-Zugang:** Account (Cloud kostenlos oder Self-hosted) und API-Keys sind
  vor Phase 2 einzurichten; Keys kommen in `.env` (niemals committen).
- **Wizard-Details:** Fragelogik, Presets und Flag-Namen werden bei der Umsetzung in
  Phase 2 festgelegt; Zielumgebungen VPS/Console werden nur vorbereitet (Folge-Befehle
  ausgeben), nicht deployt.
- **Review-Agent: Zielumgebung offen** – GitHub Actions (offizielles Muster) oder
  deployter Agent via Webhook; Entscheidung in Phase 4.
- **Phase 4 Voraussetzungen** (erst bei Freigabe prüfen): `MISTRAL_API_KEY` mit
  Workspace-Rolle mit Workflows-Zugriff; für `deploy` zusätzlich GitHub-Repo +
  verbundener GitHub-Connector in Mistral Studio; für `MistralSandbox` Rolle `cloud_user`.
- **„Kita per estrato"**: Begriff aus einer früheren Anweisung blieb ungeklärt;
  es wurde nichts dazu angenommen oder erfunden.

## 6. Quellen (offiziell, Abruf 2026-12-30)

- Quickstart: https://docs.mistral.ai/studio/agents/getting-started/quickstart
- Übersicht/Run Modes: https://docs.mistral.ai/studio/agents/overview · https://docs.mistral.ai/studio/agents/learn/where-it-runs
- Serve: https://docs.mistral.ai/studio/agents/learn/where-it-runs/serve
- Deploy (Mistral Managed Agents): https://docs.mistral.ai/studio/agents/learn/where-it-runs/deploy
- PR-Reviewer-Beispiel: https://docs.mistral.ai/studio/agents/examples/pr-reviewer
- Migration 1.1 → 1.2: https://docs.mistral.ai/studio/agents/getting-started/migrate-1-1-to-1-2
- Observability-Integrationen (inkl. Langfuse): https://docs.mistral.ai/resources/observability-integrations
- Mistral Observability (Enterprise-Hinweis): https://docs.mistral.ai/studio/observability
- Langfuse-Doku: https://langfuse.com/docs
