"""
Embeds for SUBSYSTEMS (weapons, torpedoes, AA, etc.).
"""

import discord

from .base import (
    COLOR_SUBSYSTEM,
    EMOJI_DAMAGE,
    EMOJI_RANGE,
    EMOJI_AMMO,
    EMOJI_RELOAD,
    EMOJI_INFO,
    FOOTER_TEXT,
    build_mwstats_url,
    attach_unit_image,
    fmt_num,
    fmt_range,
    get_rarity_color,
)


def _get_stat_value_block(stats: dict, key: str):
    """
    For subsystem weapon stats: returns (base, max, unit, formatted_base, formatted_max).
    """
    if not stats:
        return None, None, None, None, None

    s = stats.get(key) or {}
    base = (s.get("base") or {}).get("raw")
    maxv = (s.get("max") or {}).get("raw")
    base_fmt = (s.get("base") or {}).get("formatted")
    max_fmt = (s.get("max") or {}).get("formatted")
    unit = (s.get("unit") or {}).get("raw")
    return base, maxv, unit, base_fmt, max_fmt


def _simple_stat_line(label: str, stats: dict, key: str) -> str:
    """
    For "Vital stats" style lines: shows MAX value with unit (like MWStats does).
    """
    _, _, unit, base_fmt, max_fmt = _get_stat_value_block(stats, key)

    # Prefer max formatted, else base, else "–"
    val = max_fmt or base_fmt or "–"
    if unit:
        return f"**{label}:** {val} {unit}"
    return f"**{label}:** {val}"


def build_subsystem_embed(unit: dict) -> discord.Embed:
    """
    Build a single embed for a module / subsystem (Yu-7, LARS-2, ALKA, etc.).
    """

    name = unit.get("name", "Unknown module")
    desc = unit.get("description") or ""
    rarity = unit.get("rarityTypeString") or "Unknown"
    tier = unit.get("tierString") or "–"
    lvl = unit.get("levelInt") or 1
    nation = unit.get("countryString") or "Unknown"
    mtype = unit.get("subsystemTypeString") or "Subsystem"

    url = build_mwstats_url(unit.get("fullUrl"))
    color = get_rarity_color(rarity)

    embed = discord.Embed(
        title=name,
        description=desc,
        color=color,
        url=url,
    )

    attach_unit_image(embed, unit)

    # Info block
    info_lines = [
        f"{EMOJI_INFO} Type: **{mtype}**",
        f"🏳️ Nation: **{nation}**",
        f"⭐ Rarity: **{rarity}**",
        f"⬆️ Tier: **{tier}** • Level **{lvl}**",
    ]

    can_target = unit.get("canTargetString") or []
    if can_target:
        info_lines.append(f"🎯 Can target: **{', '.join(can_target)}**")

    embed.add_field(
        name=f"{mtype} — Details",
        value="\n".join(info_lines),
        inline=False,
    )

    # Most weapons have one entry in "weapons"
    weapons = unit.get("weapons") or []
    weapon = weapons[0] if weapons else None
    wstats = (weapon or {}).get("stats") or {}

    # -----------------------------------
    # Vital stats (like MWStats)
    # -----------------------------------
    vital_lines: list[str] = []

    vital_lines.append(_simple_stat_line("Maximum potential DPM", wstats, "dpm"))
    vital_lines.append(_simple_stat_line("Burst damage", wstats, "burstDamage"))
    vital_lines.append(_simple_stat_line("Range", wstats, "weaponFireRange"))
    vital_lines.append(_simple_stat_line("Ammo count", wstats, "ammoCount"))
    vital_lines.append(_simple_stat_line("Reload time", wstats, "weaponReload"))
    vital_lines.append(_simple_stat_line("Clip size", wstats, "weaponClipSize"))
    vital_lines.append(_simple_stat_line("Lock-on time", wstats, "lockTimeMax"))
    vital_lines.append(_simple_stat_line("Susceptible to countermeasures", wstats, "susceptibleToCountermeasures"))

    embed.add_field(
        name="📊 Vital stats",
        value="\n".join(vital_lines),
        inline=False,
    )

    # -----------------------------------
    # Damage statistics
    # -----------------------------------
    dmg_lines: list[str] = []
    dmg_lines.append(_simple_stat_line("Maximum potential DPM", wstats, "dpm"))
    dmg_lines.append(_simple_stat_line("Burst damage", wstats, "burstDamage"))
    dmg_lines.append(_simple_stat_line("Damage per shot", wstats, "projectileDamage"))
    dmg_lines.append(_simple_stat_line("Critical damage chance", wstats, "criticalDamageChance"))
    dmg_lines.append(_simple_stat_line("AOE damage", wstats, "aoeDamage"))

    embed.add_field(
        name=f"{EMOJI_DAMAGE} Damage statistics",
        value="\n".join(dmg_lines),
        inline=False,
    )

    # -----------------------------------
    # Weapon statistics
    # -----------------------------------
    weapon_lines: list[str] = []

    weapon_lines.append(_simple_stat_line("Range", wstats, "weaponFireRange"))
    weapon_lines.append(_simple_stat_line("Ammo count", wstats, "ammoCount"))
    weapon_lines.append(_simple_stat_line("Shots in volley", wstats, "weaponLaunchCount"))
    weapon_lines.append(_simple_stat_line("Projectiles per shot", wstats, "weaponFireCount"))
    weapon_lines.append(_simple_stat_line("Delay between shots", wstats, "weaponLaunchDelayMax"))
    weapon_lines.append(_simple_stat_line("Delay before firing", wstats, "weaponPreparingToFireDelayMax"))
    weapon_lines.append(_simple_stat_line("Reload time", wstats, "weaponReload"))
    weapon_lines.append(_simple_stat_line("Fire rate", wstats, "weaponFireRate"))
    weapon_lines.append(_simple_stat_line("Accuracy", wstats, "accuracy"))
    weapon_lines.append(_simple_stat_line("Recoil", wstats, "recoil"))
    weapon_lines.append(_simple_stat_line("Clip size", wstats, "weaponClipSize"))
    weapon_lines.append(_simple_stat_line("Lock-on time", wstats, "lockTimeMax"))

    embed.add_field(
        name=f"{EMOJI_RANGE} Weapon statistics",
        value="\n".join(weapon_lines),
        inline=False,
    )

    # -----------------------------------
    # Projectile statistics
    # -----------------------------------
    proj_lines: list[str] = []
    proj_lines.append(_simple_stat_line("Projectile start speed", wstats, "projectileStartSpeed"))
    proj_lines.append(_simple_stat_line("Projectile max speed", wstats, "projectileSpeed"))
    proj_lines.append(_simple_stat_line("Projectile acceleration", wstats, "projectileAcceleration"))
    proj_lines.append(_simple_stat_line("Projectile guidance", wstats, "bulletGuidance"))
    proj_lines.append(_simple_stat_line("Projectile dispersion", wstats, "projectileSpread"))
    proj_lines.append(_simple_stat_line("Projectile health", wstats, "projectileHealth"))
    proj_lines.append(_simple_stat_line("Projectile can ricochet", wstats, "projectileRicochet"))
    proj_lines.append(_simple_stat_line("Susceptible to countermeasures", wstats, "susceptibleToCountermeasures"))

    embed.add_field(
        name=f"{EMOJI_AMMO} Projectile statistics",
        value="\n".join(proj_lines),
        inline=False,
    )

    # -----------------------------------
    # Obtained from / Economy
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
