# Projektarchitektur

Stand: 2026-12-30 · Phase 1

## 1. Ist-Zustand (verifiziert am 2026-12-30)

Installierte Pakete (aus `uv.lock` / `.venv`, nur gelesen):

| Paket | Version | Rolle |
|---|---|---|
| `mistralai-agents` | 1.2.1 | Agents SDK (dieses Projekt) |
| `mistralai` | 3.14.0 | Basis-Client, stellt `from mistralai import agents` bereit |
| `mistralai-workflows` | 4.5.0 | separates Workflows-SDK (nicht Teil der Agenten-SDK) |
| `mistralai-otel-observability` | 0.6.1 | Observability/Tracing |

Projekt: uv-Projekt, Python 3.12 (`.python-version`), Src-Layout (`src/my_agent/`),
Git-Branch `main`. `pyproject.toml` erfordert `mistralai-agents>=1.1.0rc11`.

## 2. Architektur-Prinzipien

1. **Ein Agent = Modell + Instructions + Fähigkeiten** (Tools, Sandbox, Connectors,
   Skills, Hooks, Subagents, Approvals). Quelle: https://docs.mistral.ai/studio/agents/learn/agent
2. **Ein Einstiegspunkt `main.py` mit Modul-Attribut `agent`**: Die CLI
   (`agents chat/serve/info/deploy`) sucht standardmäßig genau das. Quelle:
   https://docs.mistral.ai/studio/agents/learn/where-it-runs/serve
3. **Tools als typisierte Python-Funktionen** mit `@agents.tool`; Name, Docstring und
   Parameter-Steuern das Modell. Quelle: https://docs.mistral.ai/studio/agents/learn/agent/tools
4. **Trennung der Betriebsarten** (gleicher Code, anderer Start):

   | Modus | Start | Session |
   ||---|---|---|
   | Lokal im Prozess | `agent.run(...)` / `agents chat` | endet mit dem Prozess |
   | Self-hosted | `agents serve` (Worker auf eigener Infra) | Mistral speichert, überlebt Absturz |
   | Mistral-managed | `agents deploy` | Mistral hostet, baut aus Git |

   Quelle: https://docs.mistral.ai/studio/agents/learn/where-it-runs

## 3. Zielstruktur (ab Phase 2, noch nicht umgesetzt)

```
main.py                 # Entrypoint: lädt die aktive Agenten-Definition (`agent`)
agents/                 # ein Modul pro Agenten-Typ (coding, review, research, ...)
config/                 # pro Repo: Instructions/Tools/Rechte als Konfiguration
docs/                   # plan.md, architektur.md, runbook.md
```

Pro-Repo-Varianten werden über `config/` abgebildet (gleiche Codebasis, andere
Konfiguration) – keine duplizierten Projekte. Das Modul `agents/` und `config/`
werden erst in Phase 2 angelegt, wenn die ersten lokalen Agenten dazukommen.

## 4. Sicherheitsprinzipien (verbindlich ab Phase 2/4)

Übernommen aus dem offiziellen PR-Reviewer-Beispiel
(https://docs.mistral.ai/studio/agents/examples/pr-reviewer):

- **Least Privilege:** CI-Agenten read-only; Schreibzugriffe nur mit Approval.
- **Keine Secrets im PR-Code:** Fremder Code (z. B. PR-Tests) läuft in separatem
  Workflow ohne Secrets und mit read-only Token.
- **Approvals als Policy** (`permission_mode`/`permission_policy`), Timeouts und
  Session-Abbruch gegen hängt bleibende Jobs.
- **`.env` niemals committen** (steht in `.gitignore`); Secrets über die
  Secrets-Mechanik der SDK statt im Code. Quelle:
  https://docs.mistral.ai/studio/agents/learn/agent/secrets

## 5. Abgrenzung zu anderen Produkten

- **Voice-Agenten:** separates Voice Agents SDK (Voxtral STT/TTS/Realtime) –
  https://docs.mistral.ai/studio/audio/voice-agents
- **Workflows:** separates SDK `mistralai-workflows` – https://docs.mistral.ai/studio/workflows
- **Vibe Code:** eigenständiges Coding-Agenten-Produkt von Mistral, nicht diese SDK.

Alle Quellen: offizielle Mistral-Doku, Abruf 2026-12-30.
