# Projektarchitektur

Stand: 2026-12-30 · Phase 1 (Topologie-Erweiterung 2026-12-30)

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
   Parameter steuern das Modell. Quelle: https://docs.mistral.ai/studio/agents/learn/agent/tools
4. **Trennung der Betriebsarten** (gleicher Code, anderer Start) – siehe Abschnitt 6.

## 3. Zielstruktur (ab Phase 2, noch nicht umgesetzt)

```
main.py                 # Entrypoint: lädt die aktive Agenten-Definition (`agent`)
agents/                 # ein Modul pro Agenten-Typ (coding, review, research, ...)
config/                 # pro Repo/Agent: ausfüllbare Konfiguration (Instructions, Tools, Rechte)
scripts/bootstrap.py    # interaktiver Wizard: Auswahl, Vorschau/Bestätigung, Generierung + Check
docs/                   # plan.md, architektur.md, runbook.md
```

Pro-Repo-Varianten werden über `config/` abgebildet (gleiche Codebasis, andere
Konfiguration) – keine duplizierten Projekte. `agents/`, `config/` und
`scripts/bootstrap.py` werden in Phase 2 angelegt. Das Bootstrap-Skript prüft
Voraussetzungen (Python ≥ 3.12, uv) und installierte Pakete gegen eine Soll-Liste,
installiert Fehlendes aber nur nach ausdrücklicher Bestätigung (Dry-Run als Standard)
und ist idempotent wiederholbar.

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

## 6. Betriebsumgebungen: Console, Mac, VPS (festgelegt 2026-12-30)

Dieselbe Agenten-Definition kann in drei Modi laufen; die Verteilung der geplansten
Agenten-Typen ist in `plan.md` Abschnitt 4 festgelegt.

| Umgebung | Modus | Start | Wer führt Tools aus | Wo liegen Sessions |
|---|---|---|---|---|
| **Mac** (Entwicklung) | lokal im Prozess | `agent.run(...)`, `agents chat` | Mac-Prozess | im Prozess, endet mit ihm |
| **Mac oder VPS** | self-hosted | `agents serve` (Worker) | eigene Infrastruktur (Mac/VPS) | bei Mistral gespeichert, überlebt Absturz |
| **Mistral Console** (Managed Agents) | Mistral-managed | `agents deploy` | Mistral-Infrastruktur | bei Mistral, durable |
| **GitHub Actions** (Sonderfall PR-Review) | SDK im CI-Job | Workflow mit `pr_reviewer.py` | GitHub-Runner | pro Job |

**Mechanik `serve`:** Ein langlaufender **Worker** auf Mac/VPS pollt eine Queue bei
Mistral, führt den Agenten-Loop und die Tools lokal aus und meldet jeden fertigen
Schritt zurück; Mistral speichert die Session. Voraussetzung: Agent mit `name=` und
`MISTRAL_API_KEY` mit Workflows-Workspace-Rolle.

**Mechanik `deploy` (Mistral Managed Agents):** Mistral klont das Projekt über einen
verbundenen **GitHub-Connector**, baut das **Dockerfile** und betreibt den Agenten.
Verwaltung über die Console (vom Nutzer genannt:
https://console.mistral.ai/managed-agents). Bei sensiblen Daten ist `serve` auf eigenem
VPS die datenschutzfreundlichere Variante, weil die Tools dort in der eigenen
Infrastruktur laufen.

Quellen (offiziell, Abruf 2026-12-30):
https://docs.mistral.ai/studio/agents/learn/where-it-runs ·
https://docs.mistral.ai/studio/agents/learn/where-it-runs/serve ·
https://docs.mistral.ai/studio/agents/learn/where-it-runs/deploy ·
https://docs.mistral.ai/studio/agents/examples/pr-reviewer

## 7. Telemetrie: Langfuse (entschieden 2026-12-30)

- **Begründung:** Mistral-eigene Studio-Traces (OpenTelemetry) sind laut Doku in Public
  Preview und **nur für Enterprise-Tier-Organisationen** verfügbar (30 Tage Retention);
  für dieses Projekt daher Langfuse als Telemetrie-Backend.
- **Technik:** Langfuse ist OpenTelemetry-nativ (Python-SDK); das Paket
  `mistralai-otel-observability` (0.6.1) ist bereits installiert und liefert die
  Trace-Grundlage der SDK.
- **Betrieb:** Langfuse Cloud (kostenloser Einstieg) oder self-hosted; Zugangsdaten
  (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, Host) gehören in `.env`, niemals ins Git.
- **Was getracet wird** (Empfehlung aus der Mistral-Doku): Modell-Inputs/Outputs,
  Tool-Calls, Latenz, Token-Verbrauch, Fehler – pro Agent und Turn.
- **Quellen (Abruf 2026-12-30):** https://docs.mistral.ai/studio/observability ·
  https://docs.mistral.ai/resources/observability-integrations · https://langfuse.com/docs

## 8. Wizard-Konzept (Phase 2, konzipiert 2026-12-30)

Ein Befehl startet einen interaktiven Wizard nach dem Muster des offiziellen
`mistral agents init` (Quelle: https://docs.mistral.ai/studio/agents/getting-started/quickstart).

**Ablauf:** 1) Agenten-Typ wählen → 2) Tools wählen → 3) Skills wählen → 4) Zielumgebung
wählen (Mac lokal / VPS `serve` / Console `deploy`) → 5) Zusammenfassung aller
generierten Dateien zur Bestätigung → 6) Generierung, Abhängigkeits-Check und
Installation fehlender Pakete.

**Umfang (vom Nutzer ausgewählt):**
- **Grundkonzept:** interaktive Auswahl + Bestätigung + direkte Installation.
- **Sicherheit & Validierung:** Datei-Vorschau vor dem Schreiben, automatischer
  Syntax-/Import-Check danach, Überschreib-Schutz für bestehende Configs.
- **Secrets & Rechte-Presets:** Der Wizard fragt keine Keys ab und zeigt keine;
  Hinweise auf `.env` (gitignored). Rechte-Presets nach PR-Reviewer-Muster
  (read-only vs. Approvals für Schreibzugriffe).
- **Update-Modus:** Tools/Skills später zur bestehenden Agenten-Config hinzufügen.

**Grenzen:** Bei Zielumgebung VPS/Console bereitet der Wizard alles vor und gibt die
exakten Folge-Befehle aus – deployen selbst erfordert Credentials und eine gesonderte
Kosten-Freigabe. **Nicht eingeplant** (vom Nutzer abgewählt): Test-Grundgerüst und
nicht-interaktiver Modus. Fragelogik, Presets und Flag-Namen werden bei der Umsetzung
festgelegt.
