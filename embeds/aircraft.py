"""
Embeds for AIRCRAFT (strike fighters, bombers, helis, etc.).
"""

import discord

from .base import (
    COLOR_AIRCRAFT,
    EMOJI_HEALTH,
    EMOJI_SPEED,
    EMOJI_INFO,
    EMOJI_DAMAGE,
    EMOJI_AIR,
    FOOTER_TEXT,
    build_mwstats_url,
    attach_unit_image,
    fmt_num,
    fmt_range,
    get_rarity_color,
)


def _get_stat_block(stats: dict, key: str):
    if not stats:
        return None, None, None
    s = stats.get(key) or {}
    base = (s.get("base") or {}).get("raw")
    maxv = (s.get("max") or {}).get("raw")
    unit = (s.get("unit") or {}).get("raw")
    return base, maxv, unit


def build_aircraft_embed(unit: dict) -> discord.Embed:
    """
    Build a nice embed for aircraft (like A-10).
    """

    name = unit.get("name", "Unknown aircraft")
    desc = unit.get("description") or ""
    rarity = unit.get("rarityTypeString") or "Unknown"
    tier = unit.get("tierString") or "–"
    lvl = unit.get("levelInt") or 1
    nation = unit.get("countryString") or "Unknown"
    a_type = unit.get("subsystemTypeString") or "Aircraft"

    url = build_mwstats_url(unit.get("fullUrl"))
    color = get_rarity_color(rarity)

    embed = discord.Embed(
        title=name,
        description=desc,
        color=color,
        url=url,
    )

    attach_unit_image(embed, unit)

    stats = unit.get("stats") or {}

    # -----------------------------------
    # Basic Info
    # -----------------------------------
    info_lines = [
        f"{EMOJI_INFO} Type: **{a_type}**",
        f"🏳️ Nation: **{nation}**",
        f"⭐ Rarity: **{rarity}**",
        f"⬆️ Tier: **{tier}** • Level **{lvl}**",
    ]

    # Squadron & cooldown
    sq_base, sq_max, _ = _get_stat_block(stats, "squadronSize")
    if sq_base is not None or sq_max is not None:
        b = sq_base if sq_base is not None else sq_max
        info_lines.append(f"✈️ Squadron size: **{fmt_num(b)}**")

    cd_base, cd_max, cd_unit = _get_stat_block(stats, "cooldown")
    if cd_base is not None or cd_max is not None:
        b = cd_base if cd_base is not None else cd_max
        info_lines.append(f"♻️ Cooldown: **{fmt_range(b, cd_unit or 's')}**")

    embed.add_field(
        name="✈️ Aircraft Info",
        value="\n".join(info_lines),
        inline=False,
    )

    # -----------------------------------
    # Vital stats (HP, speed, maneuverability)
    # -----------------------------------
    hp_base, hp_max, _ = _get_stat_block(stats, "health")
    man_base, man_max, _ = _get_stat_block(stats, "maneuveringAbility")
    vmin_base, vmin_max, vmin_unit = _get_stat_block(stats, "speedMin")
    vmax_base, vmax_max, vmax_unit = _get_stat_block(stats, "speedMax")
    ab_base, ab_max, ab_unit = _get_stat_block(stats, "speedAfterburner")

    vital_lines: list[str] = []

    if hp_base is not None or hp_max is not None:
        b = hp_base if hp_base is not None else hp_max
        m = hp_max if hp_max is not None else hp_base
        vital_lines.append(
            f"{EMOJI_HEALTH} Health: **{fmt_num(b)} → {fmt_num(m)}**"
        )

    if man_base is not None or man_max is not None:
        b = man_base if man_base is not None else man_max
        m = man_max if man_max is not None else man_base
        vital_lines.append(
            f"🎯 Maneuverability: **{fmt_num(b)} → {fmt_num(m)}**"
        )

    speed_lines: list[str] = []
    if vmin_base is not None or vmin_max is not None:
        b = vmin_base if vmin_base is not None else vmin_max
        m = vmin_max if vmin_max is not None else vmin_base
        speed_lines.append(f"Min: {fmt_range(b, vmin_unit or 'knots')} → {fmt_range(m, vmin_unit or 'knots')}")
    if vmax_base is not None or vmax_max is not None:
        b = vmax_base if vmax_base is not None else vmax_max
        m = vmax_max if vmax_max is not None else vmax_base
        speed_lines.append(f"Cruise: {fmt_range(b, vmax_unit or 'knots')} → {fmt_range(m, vmax_unit or 'knots')}")
    if ab_base is not None or ab_max is not None:
        b = ab_base if ab_base is not None else ab_max
        m = ab_max if ab_max is not None else ab_base
        speed_lines.append(f"Afterburner: {fmt_range(b, ab_unit or 'knots')} → {fmt_range(m, ab_unit or 'knots')}")

    if speed_lines:
        vital_lines.append(f"{EMOJI_SPEED} Speed:\n" + "\n".join(f"• {line}" for line in speed_lines))

    if vital_lines:
        embed.add_field(
            name="⚙️ Vital stats",
            value="\n".join(vital_lines),
            inline=False,
        )

    # -----------------------------------
    # Detection
    # -----------------------------------
    view_base, view_max, view_unit = _get_stat_block(stats, "viewRange")
    surf_base, surf_max, surf_unit = _get_stat_block(stats, "surfaceVisibility")
    airvis_base, airvis_max, airvis_unit = _get_stat_block(stats, "aerialVisibility")
    uw_base, uw_max, uw_unit = _get_stat_block(stats, "underwaterVisibility")

    det_lines: list[str] = []

    if view_base is not None or view_max is not None:
        b = view_base if view_base is not None else view_max
        m = view_max if view_max is not None else view_base
        det_lines.append(
            f"👁️ View range: **{fmt_range(b, view_unit or 'km')} → {fmt_range(m, view_unit or 'km')}**"
        )

    if surf_base is not None or surf_max is not None:
        b = surf_base if surf_base is not None else surf_max
        m = surf_max if surf_max is not None else surf_base
        det_lines.append(
            f"Surface vis.: **{fmt_range(b, surf_unit or 'km')} → {fmt_range(m, surf_unit or 'km')}**"
        )

    if airvis_base is not None or airvis_max is not None:
        b = airvis_base if airvis_base is not None else airvis_max
        m = airvis_max if airvis_max is not None else airvis_base
        det_lines.append(
            f"Aerial vis.: **{fmt_range(b, airvis_unit or 'km')} → {fmt_range(m, airvis_unit or 'km')}**"
        )

    if uw_base is not None or uw_max is not None:
        b = uw_base if uw_base is not None else uw_max
        m = uw_max if uw_max is not None else uw_base
        det_lines.append(
            f"Underwater vis.: **{fmt_range(b, uw_unit or 'km')} → {fmt_range(m, uw_unit or 'km')}**"
        )

    if det_lines:
        embed.add_field(
            name=f"{EMOJI_AIR} Detection",
            value="\n".join(det_lines),
            inline=False,
        )

    # -----------------------------------
    # Damage / DPM
    # -----------------------------------
    def _dpm(stat_key: str):
        s = stats.get(stat_key) or {}
        return (s.get("base") or {}).get("raw")

    dpm_total = _dpm("totalDpm")
    dpm_surface = _dpm("totalDpmSurface")
    dpm_air = _dpm("totalDpmAir")
    dpm_underwater = _dpm("totalDpmUnderwater")

    dmg_lines: list[str] = []
    if dpm_total is not None:
        dmg_lines.append(f"Total DPM: **{fmt_num(dpm_total)}**")
    if dpm_surface is not None:
        dmg_lines.append(f"Vs surface: **{fmt_num(dpm_surface)}**")
    if dpm_air is not None:
        dmg_lines.append(f"Vs air: **{fmt_num(dpm_air)}**")
    if dpm_underwater is not None:
        dmg_lines.append(f"Vs underwater: **{fmt_num(dpm_underwater)}**")

    if dmg_lines:
        embed.add_field(
            name=f"{EMOJI_DAMAGE} Damage",
            value="\n".join(dmg_lines),
            inline=False,
        )

    # -----------------------------------
    # Obtained / Economy (same rule: shop only gets buy/sell)
    # -----------------------------------
    obtains = unit.get("obtainViaString") or unit.get("obtainViaSlug") or []
    if isinstance(obtains, list) and obtains:
        obtained_str = ", ".join(str(x) for x in obtains)
    else:
        obtained_str = "Not specified"

    embed.add_field(name="📥 Obtained From", value=obtained_str, inline=False)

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
