import re
import logging

import discord
from discord import app_commands
from discord.ext import commands

from core.loader import DataLoader
from embeds.ships import build_ship_embed
from embeds.subsystems import build_subsystem_embed
from embeds.aircraft import build_aircraft_embed

# ==============================
# CONFIG
# ==============================

# 👉 Put your real token here (you said you want it in code, not .env)
import os
TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)8s  %(name)s %(message)s",
)

log = logging.getLogger("mwstats")


# ==============================
# DISCORD SETUP
# ==============================

INTENTS = discord.Intents.default()
# You enabled message content intent on the portal;
# this matches that:
INTENTS.message_content = True

bot = commands.Bot(command_prefix="!", intents=INTENTS)
tree = bot.tree


# ==============================
# DATA LOADING
# ==============================

def _normalize_text(text: str | None) -> str:
    """Lowercase + remove non-alphanumerics for search/index."""
    if text is None:
        return ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lower()
    return re.sub(r"[^a-z0-9]", "", text)


def _build_indexes(loader: DataLoader):
    """
    From loader.units (many keys for same unit) build:
      - UNITS_BY_KEY: canonical key -> unit
      - ALL_UNITS: list of unique units
    """
    units_by_key: dict[str, dict] = {}
    seen = set()

    for unit in loader.units.values():
        # Prefer hash, then id, then slug, then name
        key = (
            unit.get("hash")
            or unit.get("id")
            or unit.get("slug")
            or unit.get("name")
        )
        if not key:
            continue
        if key in seen:
            continue
        seen.add(key)
        units_by_key[str(key)] = unit

    all_units = list(units_by_key.values())
    return units_by_key, all_units


log.info("[INFO] Loading MWStats data...")
_loader = DataLoader("data")
UNITS_BY_KEY, ALL_UNITS = _build_indexes(_loader)
log.info("[INFO] Loaded %d unique units from local JSON.", len(ALL_UNITS))


# ==============================
# SEARCH / AUTOSUGGEST
# ==============================

def _unit_kind(unit: dict) -> str:
    """
    Human-readable type for labels: Ship / Torpedo / Air defence / Strike fighter / etc.
    """
    category = unit.get("_category")

    if category == "ship":
        return unit.get("unitTypeString") or "Ship"

    if category == "aircraft":
        # Aircraft JSON uses subsystemTypeString in your example
        return unit.get("subsystemTypeString") or "Aircraft"

    # For subsystems (weapons, AA, torps) we rely on subsystemTypeString
    if category == "subsystem":
        return unit.get("subsystemTypeString") or "Subsystem"

    # Fallback
    return category or "Unit"


def _build_search_blob(unit: dict) -> str:
    """
    Text we use for fuzzy searching.
    """
    parts: list[str] = [
        unit.get("name") or "",
        unit.get("id") or "",
        unit.get("slug") or "",
        unit.get("url") or "",
        unit.get("subsystemTypeString") or "",
        unit.get("unitTypeString") or "",
        unit.get("countryString") or "",
    ]

    for s in unit.get("canTargetString") or []:
        parts.append(s)

    return _normalize_text(" ".join(parts))


def _search_units_local(query: str, limit: int = 25):
    """
    Simple search for autosuggest over ALL_UNITS.
    """
    q = _normalize_text(query)

    # If user just typed `/s` and nothing else, show a nice default list:
    if not q:
        # Sort: rarity (Legendary first), tier (higher first), then name
        def default_key(u: dict):
            return (
                -(u.get("rarityTypeInt") or 0),
                -(u.get("tierInt") or 0),
                u.get("name") or "",
            )

        return sorted(ALL_UNITS, key=default_key)[:limit]

    scored: list[tuple[int, dict]] = []

    for unit in ALL_UNITS:
        blob = _build_search_blob(unit)
        if not blob:
            continue

        name_norm = _normalize_text(unit.get("name") or "")
        id_norm = _normalize_text(unit.get("id") or "")
        slug_norm = _normalize_text(unit.get("slug") or "")

        score = 0

        # Strong exact-ish matches
        if q == name_norm or q == id_norm or q == slug_norm:
            score += 200
        elif q in name_norm:
            score += 150
        elif q in id_norm:
            score += 140
        elif q in slug_norm:
            score += 130
        elif q in blob:
            score += 80

        if score > 0:
            scored.append((score, unit))

    # Order: score DESC, then rarity, tier, name
    def sort_key(item):
        score, u = item
        return (
            -score,
            -(u.get("rarityTypeInt") or 0),
            -(u.get("tierInt") or 0),
            u.get("name") or "",
        )

    scored.sort(key=sort_key)
    return [u for score, u in scored[:limit]]


def _resolve_unit_by_key(key: str) -> dict | None:
    """
    'key' is what we store in autocomplete value.
    """
    if key in UNITS_BY_KEY:
        return UNITS_BY_KEY[key]

    # Fallback: match by normalized id/slug/name
    kn = _normalize_text(key)
    for unit in ALL_UNITS:
        for candidate in (
            unit.get("hash"),
            unit.get("id"),
            unit.get("slug"),
            unit.get("name"),
        ):
            if candidate and _normalize_text(candidate) == kn:
                return unit
    return None


async def unit_autocomplete(
    interaction: discord.Interaction,
    current: str,
):
    """
    Called by Discord as user types in the /s command.
    """
    try:
        matches = _search_units_local(current, limit=20)
    except Exception as e:
        log.exception("Error in autocomplete: %s", e)
        return []

    choices: list[app_commands.Choice[str]] = []
    for unit in matches:
        name = unit.get("name") or unit.get("id") or "Unknown"
        kind = _unit_kind(unit)
        label = f"{name} [{kind}]"

        # Use hash if available, else id, else slug, else name
        key = (
            unit.get("hash")
            or unit.get("id")
            or unit.get("slug")
            or unit.get("name")
        )
        if not key:
            continue

        if len(label) > 100:
            label = label[:97] + "..."

        choices.append(app_commands.Choice(name=label, value=str(key)))

    return choices


# ==============================
# /s COMMAND
# ==============================

@tree.command(
    name="s",
    description="Show Modern Warships stats for any ship/module/aircraft (with autosuggest).",
)
@app_commands.describe(
    unit="Start typing a ship / module / aircraft name (Yamato, Yu-7, LARS-2, A-10, etc.)"
)
@app_commands.autocomplete(unit=unit_autocomplete)
async def s(interaction: discord.Interaction, unit: str):
    """
    Main slash command: /s <unit>
    """
    await interaction.response.defer(ephemeral=False, thinking=True)

    data = _resolve_unit_by_key(unit)
    if not data:
        await interaction.followup.send("❌ Item not found.")
        return

    category = data.get("_category")
    try:
        if category == "ship":
            embed = build_ship_embed(data)
        elif category == "subsystem":
            embed = build_subsystem_embed(data)
        elif category == "aircraft":
            embed = build_aircraft_embed(data)
        else:
            # Fallback – treat as subsystem
            embed = build_subsystem_embed(data)
    except Exception as e:
        log.exception("Error building embed for %s: %s", unit, e)
        await interaction.followup.send("❌ Failed to build embed for this item.")
        return

    await interaction.followup.send(embed=embed)


# ==============================
# EVENTS
# ==============================

@bot.event
async def on_ready():
    log.info("[READY] Logged in as %s (%d)", bot.user, bot.user.id)
    try:
        synced = await tree.sync()
        log.info("[INFO] Slash commands synced (%d commands).", len(synced))
    except Exception as e:
        log.exception("Failed to sync commands: %s", e)


# ==============================
# MAIN
# ==============================

if __name__ == "__main__":
    if TOKEN == "PUT_YOUR_BOT_TOKEN_HERE":
        raise SystemExit("Please put your Discord bot token into TOKEN in bot.py first.")
    bot.run(TOKEN)
