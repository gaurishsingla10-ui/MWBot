"""
Embeds for SHIPS.
"""

import discord

from .base import (
    COLOR_SHIP,
    EMOJI_HEALTH,
    EMOJI_SPEED,
    EMOJI_INFO,
    EMOJI_RANGE,
    EMOJI_DAMAGE,
    EMOJI_AIR,
    EMOJI_SHIP,
    EMOJI_SUB,
    FOOTER_TEXT,
    build_mwstats_url,
    attach_unit_image,
    fmt_num,
    fmt_range,
    make_bar_line,
    get_rarity_color,
)


def _get_stat_block(stats: dict, key: str):
    """Return (base_raw, max_raw, unit_raw) for a stat key safely."""
    if not stats:
        return None, None, None

    s = stats.get(key) or {}
    base_raw = (s.get("base") or {}).get("raw")
    max_raw = (s.get("max") or {}).get("raw")
    unit = (s.get("unit") or {}).get("raw")
    return base_raw, max_raw, unit


def build_ship_embed(unit: dict) -> discord.Embed:
    """
    Build a SINGLE fancy embed for ships.
    (Your /s command sends only one embed, so we pack everything into this one.)
    """

    name = unit.get("name", "Unknown ship")
    desc = unit.get("description") or ""
    rarity = unit.get("rarityTypeString") or "Unknown"
    tier = unit.get("tierString") or "–"
    lvl = unit.get("levelInt") or 1
    nation = unit.get("countryString") or "Unknown"
    ship_type = unit.get("unitTypeString") or "Ship"

    url = build_mwstats_url(unit.get("fullUrl"))
    color = get_rarity_color(rarity)

    embed = discord.Embed(
        title=name,
        description=desc,
        color=color,
        url=url,
    )

    attach_unit_image(embed, unit)

    # -----------------------------------
    # Ship Info
    # -----------------------------------
    info_lines = [
        f"{EMOJI_INFO} Type: **{ship_type}**",
        f"🏳️ Nation: **{nation}**",
        f"⭐ Rarity: **{rarity}**",
        f"⬆️ Tier: **{tier}** • Level **{lvl}**",
    ]
    embed.add_field(name="⚓ Ship Info", value="\n".join(info_lines), inline=False)

    stats = unit.get("stats") or {}

    # -----------------------------------
    # Vital stats: HP, speed, maneuvering
    # -----------------------------------
    hp_base, hp_max, _ = _get_stat_block(stats, "health")
    spd_base, spd_max, spd_unit = _get_stat_block(stats, "speed")
    turn_base, turn_max, _ = _get_stat_block(stats, "maneuveringAbility")

    vital_lines: list[str] = []

    if hp_base is not None or hp_max is not None:
        vital_lines.append(make_bar_line("Hull strength", hp_base, hp_max, None))

    if spd_base is not None or spd_max is not None:
        vital_lines.append(make_bar_line("Speed", spd_base, spd_max, spd_unit or "knots"))

    if turn_base is not None or turn_max is not None:
        vital_lines.append(make_bar_line("Maneuverability", turn_base, turn_max, None))

    if vital_lines:
        embed.add_field(
            name=f"{EMOJI_HEALTH} Vital Stats",
            value="\n".join(vital_lines),
            inline=False,
        )

    # -----------------------------------
    # Detection
    # -----------------------------------
    view_base, view_max, view_unit = _get_stat_block(stats, "viewRange")
    surf_base, surf_max, surf_unit = _get_stat_block(stats, "surfaceVisibility")
    air_base, air_max, air_unit = _get_stat_block(stats, "aerialVisibility")
    uw_base, uw_max, uw_unit = _get_stat_block(stats, "underwaterVisibility")

    det_lines: list[str] = []

    if view_base is not None or view_max is not None:
        b = view_base if view_base is not None else view_max
        m = view_max if view_max is not None else view_base
        det_lines.append(
            f"👁️ View range: **{fmt_range(b, view_unit)} → {fmt_range(m, view_unit)}**"
        )

    if surf_base is not None or surf_max is not None:
        b = surf_base if surf_base is not None else surf_max
        m = surf_max if surf_max is not None else surf_base
        det_lines.append(
            f"{EMOJI_SHIP} Surface visibility: **{fmt_range(b, surf_unit)} → {fmt_range(m, surf_unit)}**"
        )

    if air_base is not None or air_max is not None:
        b = air_base if air_base is not None else air_max
        m = air_max if air_max is not None else air_base
        det_lines.append(
            f"{EMOJI_AIR} Aerial visibility: **{fmt_range(b, air_unit)} → {fmt_range(m, air_unit)}**"
        )

    if uw_base is not None or uw_max is not None:
        b = uw_base if uw_base is not None else uw_max
        m = uw_max if uw_max is not None else uw_base
        det_lines.append(
            f"{EMOJI_SUB} Underwater visibility: **{fmt_range(b, uw_unit)} → {fmt_range(m, uw_unit)}**"
        )

    if det_lines:
        embed.add_field(name="🔭 Detection", value="\n".join(det_lines), inline=False)

    # -----------------------------------
    # DPM
    # -----------------------------------
    def _dpm(stat_key: str):
        s = stats.get(stat_key) or {}
        return (s.get("base") or {}).get("raw")

    dpm_total = _dpm("totalDpm")
    dpm_surface = _dpm("totalDpmSurface")
    dpm_air = _dpm("totalDpmAir")
    dpm_underwater = _dpm("totalDpmUnderwater")

    dpm_lines: list[str] = []

    if dpm_total is not None:
        dpm_lines.append(f"Total: **{fmt_num(dpm_total)}**")
    if dpm_surface is not None:
        dpm_lines.append(f"Vs surface: **{fmt_num(dpm_surface)}**")
    if dpm_air is not None:
        dpm_lines.append(f"Vs air: **{fmt_num(dpm_air)}**")
    if dpm_underwater is not None:
        dpm_lines.append(f"Vs underwater: **{fmt_num(dpm_underwater)}**")

    if dpm_lines:
        embed.add_field(
            name=f"{EMOJI_DAMAGE} Damage per Minute",
            value="\n".join(dpm_lines),
            inline=False,
        )

    # -----------------------------------
    # Obtained from
    # -----------------------------------
    obtains = unit.get("obtainViaString") or unit.get("obtainViaSlug") or []
    if isinstance(obtains, list) and obtains:
        obtained_str = ", ".join(str(x) for x in obtains)
    else:
        obtained_str = "Not specified"

    embed.add_field(name="📥 Obtained From", value=obtained_str, inline=False)

    # -----------------------------------
    # Economy (shop items only)
    # -----------------------------------
    price_value = unit.get("priceValueInt")
    price_unit = unit.get("priceUnitString") or unit.get("purchaseCurrencySlug")
    obtain_slugs = unit.get("obtainViaSlug") or []

    econ_lines: list[str] = []
    if price_value and any("shop" in str(s) for s in obtain_slugs):
        buy_str = f"{fmt_num(price_value)} {price_unit or ''}".strip()
        sell_val = price_value // 2
        sell_str = f"{fmt_num(sell_val)} {price_unit or ''}".strip()
        econ_lines.append(f"Buy: **{buy_str}**")
        econ_lines.append(f"Sell: **{sell_str}**")

    if econ_lines:
        embed.add_field(
            name="💰 Economy (Shop items)",
            value="\n".join(econ_lines),
            inline=False,
        )

    embed.set_footer(text=FOOTER_TEXT)
    return embed
