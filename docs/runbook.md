# Runbook: Betrieb des Phase-1-Agenten

Stand: 2026-12-30 · Gilt für `main.py` (Chat-/Tool-Agent, lokal auf dem Mac)

## 1. Voraussetzungen

- [uv](https://docs.astral.sh/uv/) und Python 3.12 (durch `.python-version` gesetzt)
- Mistral API Key: `MISTRAL_API_KEY` in der Projekt-Datei `.env`
  (`.env` steht in `.gitignore` und wird **niemals** committet)
- Abhängigkeiten installieren: `uv sync`

## 2. Starten (Mac, lokal)

```bash
# Eine Frage stellen (ein Turn, dann Ende)
uv run --env-file .env python main.py

# Interaktiver Terminal-Chat (Strg+D oder /exit beendet)
uv run --env-file .env agents chat

# Eine Nachricht im Chat, dann Exit
uv run --env-file .env agents chat -m "Will it rain in Paris in 3 days?"
```

Hinweise:
- Nur die **Modell-Aufrufe** gehen an Mistral; Tools laufen lokal im Prozess.
- Der Chat hält die Session-Historie; der Agent erinnert frühere Nachrichten.
- Alternativ mit installierter Mistral CLI: `mistral agents chat` – laut Doku macht
  `uv run --env-file .env agents …` dasselbe wie `mistral agents …`.

## 3. Eigenes Tool hinzufügen

Muster (offizieller Quickstart):

```python
@agents.tool
async def my_tool(city: str, days: int) -> list[str]:
    """One-line description the model reads to decide when to call this."""
    ...

agent = agents.Agent(
    model="mistral-large-latest",
    name="my-agent",
    instructions="...",
    tools=[get_weather, get_forecast, my_tool],  # hier registrieren
)
```

Danach Chat neu starten – das ist der schnellste Entwicklungs-Loop.

## 4. Prüfen ohne API-Kosten

```bash
# Syntax prüfen (kein Netz, kein API-Key)
.venv/bin/python -m py_compile main.py

# SDK-Version anzeigen
uv run agents --version
```

Echte Läufe (`python main.py`, `agents chat`) verbrauchen API-Guthaben und sind
kostenpflichtig – vor dem ersten echten Lauf kurz ankündigen.

## 5. Troubleshooting

| Symptom | Ursache / Fix |
|---|---|
| `agents`-Befehl fehlt | CLI-Extra nötig: `uv add "mistralai-agents[cli]"` (siehe SDK-Hinweis in `mistralai/agents/_cli.py`) |
| Auth-Fehler (401) | `MISTRAL_API_KEY` fehlt/falsch in `.env` oder Shell |
| CLI findet den Agenten nicht | Modul-Attribut muss `agent` heißen und in `main.py` liegen |
| Tool wird nicht aufgerufen | Docstring/Typhinweise des Tools prüfen; Frage präziser stellen |

## 6. Scaffold-Skript und Langfuse (geplant für Phase 2, noch nicht vorhanden)

**Bootstrap-Skript** (Abhängigkeits-Check + Installation nach Bestätigung):
```bash
uv run python scripts/bootstrap.py          # Dry-Run: prüft nur, installiert nichts
uv run python scripts/bootstrap.py --yes    # installiert Fehlendes nach Bestätigung
```
- Prüft Python ≥ 3.12, uv und installierte Pakete gegen die Soll-Liste; idempotent.

**Langfuse-Anbindung** (Telemetrie, entschieden 2026-12-30):
```bash
# in .env (niemals committen):
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com   # oder eigene Self-hosted-URL
```
- Langfuse Cloud (kostenloser Einstieg) oder self-hosted; Details bei Umsetzung in
  Phase 2 gegen die aktuelle Langfuse-Doku prüfen (https://langfuse.com/docs).

## 7. Betriebsumgebungen ab Phase 4 (kostenpflichtig, nur nach gesonderter Freigabe)

Verteilung gemäß `plan.md` Abschnitt 4 (Console / Mac / VPS).

**VPS (self-hosted, `agents serve`):**
```bash
# Auf dem VPS, im Projektverzeichnis:
uv run --env-file .env agents serve
```
- Startet einen langlaufenden Worker; Tools laufen auf dem VPS, Sessions speichert Mistral.
- Voraussetzung: Agent mit `name=`, `MISTRAL_API_KEY` mit Workspace-Rolle mit
  Workflows-Zugriff.
- **Offen:** VPS-Spezifikationen (OS, Docker, Ressourcen) sind noch unbekannt und
  vor Phase 4 zu klären.

**Mistral Console (Managed Agents, `agents deploy`):**
```bash
# Lokal: committen und pushen, dann:
mistral agents deploy     # oder: uv run --env-file .env agents deploy
```
- Mistral baut aus dem gepushten Git-Stand (Dockerfile; die CLI bietet an, eines zu
  erzeugen) und hostet den Agenten. Verwaltung: https://console.mistral.ai/managed-agents
- Voraussetzungen: GitHub-Repo + verbundener GitHub-Connector in Mistral Studio,
  Workspace-Rolle mit Workflows-Zugriff; für `MistralSandbox` zusätzlich `cloud_user`.

**GitHub Actions (PR-Review-Agent, offizielles Muster):**
- Code nach `.github/scripts/pr_reviewer.py`, Workflows nach `.github/workflows/`,
  `MISTRAL_API_KEY` als Repo-Secret (`gh secret set MISTRAL_API_KEY`).
- Läuft auf GitHub-Runnern; read-only Token, PR-Testcode ohne Secrets.
- Vorlage: https://docs.mistral.ai/studio/agents/examples/pr-reviewer

Quellen: https://docs.mistral.ai/studio/agents/learn/where-it-runs/serve ·
https://docs.mistral.ai/studio/agents/learn/where-it-runs/deploy

## 8. Quellen (offiziell, Abruf 2026-12-30)

- Quickstart: https://docs.mistral.ai/studio/agents/getting-started/quickstart
- CLI-Referenz: https://docs.mistral.ai/studio/agents/reference/cli
- Tools: https://docs.mistral.ai/studio/agents/learn/agent/tools
- Testing: https://docs.mistral.ai/studio/agents/reference/testing
- Observability-Integrationen: https://docs.mistral.ai/resources/observability-integrations
- Langfuse-Doku: https://langfuse.com/docs
