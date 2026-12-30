# Runbook: Betrieb des Phase-1-Agenten

Stand: 2026-12-30 · Gilt für `main.py` (Chat-/Tool-Agent, lokal)

## 1. Voraussetzungen

- [uv](https://docs.astral.sh/uv/) und Python 3.12 (durch `.python-version` gesetzt)
- Mistral API Key: `MISTRAL_API_KEY` in der Projekt-Datei `.env`
  (`.env` steht in `.gitignore` und wird **niemals** committet)
- Abhängigkeiten installieren: `uv sync`

## 2. Starten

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
- Alternativ mit installierter Mistral CLI: `mistral agents chat` (liest den Key aus
  Shell, `.env` oder `mistral login --api-key`).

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

## 6. Ausblick Phase 4 (nur nach gesonderter Freigabe, kostenpflichtig)

- `agents serve` (self-hosted Worker) und `agents deploy` (Mistral-managed) brauchen:
  Agenten mit explizitem `name=`, `MISTRAL_API_KEY` mit Workspace-Rolle mit
  Workflows-Zugriff; `deploy` zusätzlich GitHub-Repo + GitHub-Connector in Studio und
  ein Dockerfile (die CLI bietet an, eines zu erzeugen).
- Quellen: https://docs.mistral.ai/studio/agents/learn/where-it-runs/serve ·
  https://docs.mistral.ai/studio/agents/learn/where-it-runs/deploy

## 7. Quellen (offiziell, Abruf 2026-12-30)

- Quickstart: https://docs.mistral.ai/studio/agents/getting-started/quickstart
- CLI-Referenz: https://docs.mistral.ai/studio/agents/reference/cli
- Tools: https://docs.mistral.ai/studio/agents/learn/agent/tools
- Testing: https://docs.mistral.ai/studio/agents/reference/testing
