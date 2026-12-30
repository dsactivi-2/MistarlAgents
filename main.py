"""Phase 1: Chat- und Tool-Agent (laeuft lokal im eigenen Prozess, ohne Sandbox).

Vorlage: offizieller Mistral-Quickstart
https://docs.mistral.ai/studio/agents/getting-started/quickstart (Abruf 2026-12-30)

Start:
    uv run --env-file .env python main.py   # eine Frage stellen
    uv run --env-file .env agents chat      # interaktiver Terminal-Chat

Voraussetzung: MISTRAL_API_KEY in der Projekt-.env (niemals committen).
"""

import asyncio

from mistralai import agents


@agents.tool
async def get_weather(city: str) -> dict[str, str]:
    """Weather for a city."""
    return {"weather": f"sunny in {city}"}


@agents.tool
async def get_forecast(city: str, days: int) -> list[str]:
    """Weather forecast for a city, one line per day."""
    return [f"day {day}: rain in {city}" for day in range(1, days + 1)]


# Die Mistral CLI (agents chat/serve/deploy) sucht standardmaessig ein
# Modul-Attribut `agent` in main.py.
agent = agents.Agent(
    model="mistral-large-latest",
    name="my-agent",
    instructions="You are a friendly agent. Tell us the weather in a city.",
    tools=[get_weather, get_forecast],
)


async def main() -> None:
    result = await agent.run("What's the weather in Paris?")
    print(result.text)


if __name__ == "__main__":
    asyncio.run(main())
