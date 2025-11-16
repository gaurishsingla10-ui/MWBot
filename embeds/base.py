import discord

# ============================================================
# CONSTANTS
# ============================================================

MWSTATS_BASE_URL = "https://mwstats.info"
FOOTER_TEXT = "Developed by MR.Panther II • Data from MWStats (mwstats.info)"

# Colors
COLOR_SHIP = discord.Color.from_rgb(0, 110, 255)
COLOR_SUBSYSTEM = discord.Color.from_rgb(255, 170, 0)
COLOR_AIRCRAFT = discord.Color.from_rgb(0, 200, 140)

# Emojis
EMOJI_HEALTH = "❤️"
EMOJI_SPEED = "⚡"
EMOJI_RANGE = "🎯"
EMOJI_DAMAGE = "💥"
EMOJI_AMMO = "🧨"
EMOJI_RELOAD = "🔄"
EMOJI_AIR = "✈️"
EMOJI_SHIP = "🚢"
EMOJI_SUB = "⚓"
EMOJI_INFO = "ℹ️"

# Generic map for some stats
STAT_EMOJI = {
    "health": EMOJI_HEALTH,
    "speed": EMOJI_SPEED,
    "range": EMOJI_RANGE,
    "damage": EMOJI_DAMAGE,
    "ammo": EMOJI_AMMO,
    "reload": EMOJI_RELOAD,
}

RARITY_COLORS = {
    "Common": discord.Color.light_grey(),
    "Enhanced": discord.Color.blue(),
    "Rare": discord.Color.purple(),
    "Epic": discord.Color.gold(),
    "Legendary": discord.Color.red(),
}


# ============================================================
# FORMATTING HELPERS
# ============================================================

def fmt_num(value) -> str:
    """Format numbers with thousands separators. Handles None safely."""
    if value is None:
        return "–"
    try:
        num = float(value)
    except Exception:
        return str(value)

    if num.is_integer():
        return f"{int(num):,}"
    return f"{num:,.2f}"


def fmt_range(value, unit: str | None = None) -> str:
    if value is None:
        return "–"
    s = fmt_num(value)
    if unit:
        return f"{s} {unit}"
    return s


def fmt_percent(value) -> str:
    if value is None:
        return "–"
    try:
        num = float(value) * 100.0
    except Exception:
        return "–"
    return f"{num:.0f} %"


# ============================================================
# SIMPLE TEXT BAR
# ============================================================

def bar(value, maximum, length: int = 10) -> str:
    """
    Makes a bar like █████░░░░░.
    Used only for *visual* look; exact value is printed separately.
    """
    try:
        v = float(value)
        mx = float(maximum)
    except Exception:
        return "–"

    if mx <= 0:
        return "–"

    ratio = max(0.0, min(v / mx, 1.0))
    filled = int(ratio * length)
    empty = length - filled
    return "█" * filled + "░" * empty


def make_bar_line(label: str, base, max_value, unit: str | None = None) -> str:
    """
    Example:
      **Hull strength:** █████░░░░  460 000 → 598 000
    """
    if base is None and max_value is None:
        return f"**{label}:** –"

    # Pick non-None values for numbers
    b = base if base is not None else max_value
    m = max_value if max_value is not None else base

    b_txt = fmt_range(b, unit)
    m_txt = fmt_range(m, unit)

    bar_str = bar(b, m) if b is not None and m is not None else "–"
    return f"**{label}:** {bar_str}  {b_txt} → {m_txt}"


# ============================================================
# RARITY / COLORS
# ============================================================

def get_rarity_color(rarity: str | None) -> discord.Color:
    if not rarity:
        return discord.Color.teal()
    return RARITY_COLORS.get(rarity, discord.Color.teal())


# ============================================================
# IMAGE & URL HELPERS
# ============================================================

def build_mwstats_url(path: str | None) -> str | None:
    """
    Turn JSON's 'fullUrl' or image relative path into a full https://mwstats.info/... URL.
    """
    if not path:
        return None
    if path.startswith("http://") or path.startswith("https://"):
        return path
    if not path.startswith("/"):
        path = "/" + path
    return MWSTATS_BASE_URL + path


def attach_unit_image(embed: discord.Embed, unit: dict) -> discord.Embed:
    """
    Puts a nice image in the top-right corner if available.
    Priorities: transparentImageUrl -> compositeSquareImageUrl -> imageUrl
    """
    url = None

    # transparent sprite
    if unit.get("transparentImageUrl"):
        url = build_mwstats_url(unit["transparentImageUrl"])
    # composite square
    elif unit.get("compositeSquareImageUrl"):
        url = build_mwstats_url(unit["compositeSquareImageUrl"])
    # plain image
    elif unit.get("imageUrl"):
        url = build_mwstats_url(unit["imageUrl"])

    if url:
        embed.set_thumbnail(url=url)

    return embed


# ============================================================
# GENERIC EMBED CREATOR (OPTIONAL)
# ============================================================

def create_embed(
    title: str,
    description: str | None = None,
    color: discord.Color | None = None,
    url: str | None = None,
) -> discord.Embed:
    """
    Small helper so even if something imports `create_embed`,
    it will just work.
    """
    embed = discord.Embed(
        title=title,
        description=description or "",
        color=color or discord.Color.dark_teal(),
    )
    if url:
        embed.url = url
    embed.set_footer(text=FOOTER_TEXT)
    return embed
