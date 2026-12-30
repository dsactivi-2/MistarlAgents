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
- **Kostenpflichtige Schritte** (echte API-Nutzung in Produktion, `serve`/`deploy`)
  nur nach **gesonderter Freigabe**.

## 3. Phasenplan

| Phase | Inhalt | Betriebsart | Kosten | Status |
|---|---|---|---|---|
| 1 – Fundament | Projektstruktur, Chat-/Tool-Agent in `main.py`, Doku (Plan, Architektur, Runbook) | lokal im Prozess | keine Infrastruktur | **umgesetzt (dieser Stand)** |
| 2 – Lokale Agenten | Coding-, Test-, Review-, Research-Agent mit Sandbox | lokal | keine Infrastruktur | offen |
| 3 – Multi-Agent | Subagents, QA-Swarm-Konzept | lokal | keine Infrastruktur | offen |
| 4 – Produktion | Always-on-Bot (`agents serve`), GitHub-Action-PR-Reviewer, ggf. `agents deploy` | self-hosted / Mistral-managed | **API-Kosten, gesonderte Freigabe** | offen |

## 4. Risiken und offene Punkte

- **Public Preview:** Managed Agents und Agents SDK sind laut Doku in Public Preview;
  API, Verhalten und Limits können sich ändern. Versionen pinnen und Migrationsguides
  beachten (offizieller Guide 1.1 → 1.2 vorhanden).
- **Version-Pinning:** `pyproject.toml` verlangt aktuell `mistralai-agents>=1.1.0rc11`.
  Die Doku empfiehlt für manuelle Installationen `uv add "mistralai-agents>=1.2.1,<1.3"`.
  Empfehlung: bei Gelegenheit auf diesen Bereich umstellen (nicht Teil dieses Commits).
- **Phase 4 Voraussetzungen** (erst bei Freigabe prüfen): `MISTRAL_API_KEY` mit
  Workspace-Rolle mit Workflows-Zugriff; für `deploy` zusätzlich GitHub-Repo +
  verbundener GitHub-Connector in Mistral Studio; für `MistralSandbox` Rolle `cloud_user`.
- **„Kita per estrato"**: Begriff aus einer früheren Anweisung blieb ungeklärt;
  es wurde nichts dazu angenommen oder erfunden.

## 5. Quellen (offiziell, Abruf 2026-12-30)

- Quickstart: https://docs.mistral.ai/studio/agents/getting-started/quickstart
- Übersicht/Run Modes: https://docs.mistral.ai/studio/agents/overview · https://docs.mistral.ai/studio/agents/learn/where-it-runs
- Serve: https://docs.mistral.ai/studio/agents/learn/where-it-runs/serve
- Deploy: https://docs.mistral.ai/studio/agents/learn/where-it-runs/deploy
- PR-Reviewer-Beispiel: https://docs.mistral.ai/studio/agents/examples/pr-reviewer
- Migration 1.1 → 1.2: https://docs.mistral.ai/studio/agents/getting-started/migrate-1-1-to-1-2
