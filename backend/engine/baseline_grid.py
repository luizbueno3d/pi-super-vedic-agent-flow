"""Baseline Grid V2 for premium Life Map readings.

This module collects the richer Jyotish evidence layers used by the commercial
Life Map product. It deliberately separates high-confidence core facts from
cautious/internal layers so the AI prompt can weigh the chart without inventing
missing astrology.
"""

from __future__ import annotations

from datetime import date
from math import floor

from .aspects import aspect_to_dict, conjunction_to_dict, find_aspects, find_conjunctions
from .charts import VARGA_META
from .ephemeris import RASHIS, RASHI_LORDS, ChartData
from .jaimini import get_jaimini_sign_aspects
from .shadbala import _get_dignity, get_combustion_status, get_sign_relationship
from .transits import calculate_transits, transit_to_dict

KENDRA_HOUSES = {1, 4, 7, 10}
TRIKONA_HOUSES = {1, 5, 9}
DUSTHANA_HOUSES = {6, 8, 12}
UPACHAYA_HOUSES = {3, 6, 10, 11}
TIER2_VARGAS = ['D2', 'D3', 'D4', 'D7', 'D12', 'D30']
TRANSIT_FOCUS = ['Saturn', 'Jupiter', 'Rahu', 'Ketu']
VARA_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def _house_topic_type(house: int) -> list[str]:
    tags = []
    if house in KENDRA_HOUSES:
        tags.append('kendra/angular')
    if house in TRIKONA_HOUSES:
        tags.append('trikona/trinal')
    if house in DUSTHANA_HOUSES:
        tags.append('dusthana/challenge')
    if house in UPACHAYA_HOUSES:
        tags.append('upachaya/growth-through-effort')
    return tags or ['standard']


def _safe_planet_dict(chart: ChartData, planet: str) -> dict | None:
    position = chart.planets.get(planet)
    if not position:
        return None
    return {
        'planet': planet,
        'sign': position.rashi,
        'sign_index': position.rashi_index,
        'house': position.house,
        'nakshatra': position.nakshatra,
        'nakshatra_index': position.nakshatra_index,
        'pada': position.pada,
        'degree_in_sign': round(position.degree_in_sign, 4),
        'longitude': round(position.longitude, 4),
        'retrograde': position.retrograde,
    }


def _functional_role(planet: str, ruled_houses: list[int]) -> str:
    if not ruled_houses:
        return 'not_classified'
    if any(h in TRIKONA_HOUSES for h in ruled_houses) and not any(h in DUSTHANA_HOUSES for h in ruled_houses):
        return 'functional_benefic_leaning'
    if any(h in DUSTHANA_HOUSES for h in ruled_houses) and not any(h in TRIKONA_HOUSES for h in ruled_houses):
        return 'functional_malefic_leaning'
    if any(h in KENDRA_HOUSES for h in ruled_houses) and any(h in TRIKONA_HOUSES for h in ruled_houses):
        return 'yogakaraka_or_high_support_potential'
    return 'mixed_functional_role'


def _planet_condition_grid(chart: ChartData, rulerships: dict, kp, vargas: dict) -> dict:
    sun_lon = chart.planets['Sun'].longitude
    d9_signs = vargas.get('D9', {}).get('signs', {})
    d10_signs = vargas.get('D10', {}).get('signs', {})
    conditions = {}
    for name, planet in chart.planets.items():
        ruled_houses = rulerships.get(name, [])
        conditions[name] = {
            'sign': planet.rashi,
            'house': planet.house,
            'bcc_house': kp.planets[name].kp_house if name in kp.planets else None,
            'ruled_houses': ruled_houses,
            'house_types': _house_topic_type(planet.house),
            'dignity': _get_dignity(name, planet.rashi_index),
            'sign_lord_relationship': get_sign_relationship(name, planet.rashi_index),
            'combustion': get_combustion_status(name, planet.longitude, sun_lon, planet.retrograde),
            'retrograde': planet.retrograde,
            'functional_role': _functional_role(name, ruled_houses),
            'nakshatra': planet.nakshatra,
            'pada': planet.pada,
            'nakshatra_lord': None,  # populated by nakshatra_layer; kept explicit to avoid pretending more than we store
            'd9_sign': d9_signs.get(name),
            'd10_sign': d10_signs.get(name),
        }
    return conditions


def _nakshatra_layer(chart: ChartData, current_dasha: dict) -> dict:
    focus = ['Asc', 'Moon', 'Sun']
    for level in ['mahadasha', 'antardasha', 'pratyantardasha']:
        period = current_dasha.get(level) or {}
        lord = period.get('lord')
        if lord:
            focus.append(lord)
    results = {'Asc': _safe_asc_nakshatra(chart)}
    for name in dict.fromkeys(focus):
        if name == 'Asc':
            continue
        data = _safe_planet_dict(chart, name)
        if data:
            results[name] = {
                **data,
                'why_included': 'core luminary/identity point or active dasha lord',
            }
    return results


def _safe_asc_nakshatra(chart: ChartData) -> dict:
    asc = chart.ascendant
    return {
        'point': 'Ascendant',
        'sign': asc.rashi,
        'sign_index': asc.rashi_index,
        'house': 1,
        'nakshatra': asc.nakshatra,
        'nakshatra_index': asc.nakshatra_index,
        'pada': asc.pada,
        'degree_in_sign': round(asc.degree_in_sign, 4),
        'longitude': round(asc.longitude, 4),
        'why_included': 'birth doorway and body/life orientation',
    }


def _dasha_lord_condition(chart: ChartData, current_dasha: dict, conditions: dict) -> dict:
    result = {}
    for level in ['mahadasha', 'antardasha', 'pratyantardasha']:
        period = current_dasha.get(level)
        if not period:
            result[level] = None
            continue
        lord = period.get('lord')
        result[level] = {
            'planet': lord,
            'period': period,
            **(conditions.get(lord, {})),
            'relationship_to_lagna': _relative_house(chart.ascendant.rashi_index, chart.planets[lord].rashi_index) if lord in chart.planets else None,
            'relationship_to_moon': _relative_house(chart.planets['Moon'].rashi_index, chart.planets[lord].rashi_index) if lord in chart.planets else None,
        }
    return result


def _relative_house(from_sign_idx: int, to_sign_idx: int) -> int:
    return ((to_sign_idx - from_sign_idx) % 12) + 1


def _house_strengths(chart: ChartData, rulerships: dict, ashtakavarga_summary: dict, shadbala_summary: dict) -> dict:
    lord_by_house = {}
    for planet, houses in rulerships.items():
        for house in houses:
            lord_by_house[house] = planet
    planet_scores = shadbala_summary.get('planet_scores', {})
    house_scores = ashtakavarga_summary.get('house_scores', {})
    houses = {}
    for house in range(1, 13):
        lord = lord_by_house.get(house)
        houses[house] = {
            'house': house,
            'types': _house_topic_type(house),
            'lord': lord,
            'lord_house': chart.planets[lord].house if lord in chart.planets else None,
            'lord_dignity': planet_scores.get(lord, {}).get('dignity') if lord else None,
            'lord_shadbala_score': planet_scores.get(lord, {}).get('score') if lord else None,
            'ashtakavarga_score': house_scores.get(house) or house_scores.get(str(house)),
        }
    emphasis = {
        'kendra_planets': [name for name, planet in chart.planets.items() if planet.house in KENDRA_HOUSES],
        'trikona_planets': [name for name, planet in chart.planets.items() if planet.house in TRIKONA_HOUSES],
        'dusthana_planets': [name for name, planet in chart.planets.items() if planet.house in DUSTHANA_HOUSES],
        'upachaya_planets': [name for name, planet in chart.planets.items() if planet.house in UPACHAYA_HOUSES],
    }
    return {'houses': houses, 'emphasis': emphasis}


def _aspect_quality(chart: ChartData) -> dict:
    conjunctions = [conjunction_to_dict(item) for item in find_conjunctions(chart.planets)]
    aspects = [aspect_to_dict(item) for item in find_aspects(chart.planets)]
    return {
        'conjunctions': sorted(conjunctions, key=lambda item: item['orb']),
        'tight_conjunctions': [item for item in conjunctions if item.get('tight')],
        'aspects': sorted(aspects, key=lambda item: item['orb']),
        'close_aspects': [item for item in aspects if item.get('orb', 99) <= 6],
        'note': 'Graha drishti and conjunctions are evidence-weighting tools; they do not override D1/lordship by themselves.',
    }


def _arudha_for_house(chart: ChartData, rulerships: dict, house: int) -> dict | None:
    asc_idx = chart.ascendant.rashi_index
    house_sign_idx = (asc_idx + house - 1) % 12
    lord = None
    for planet, houses in rulerships.items():
        if house in houses:
            lord = planet
            break
    if not lord or lord not in chart.planets:
        return None
    lord_idx = chart.planets[lord].rashi_index
    distance = (lord_idx - house_sign_idx) % 12
    arudha_idx = (lord_idx + distance) % 12
    # Classical exception: if pada falls in same or 7th from source, take 10th from there.
    if arudha_idx == house_sign_idx or arudha_idx == (house_sign_idx + 6) % 12:
        arudha_idx = (arudha_idx + 9) % 12
    return {
        'source_house': house,
        'source_sign': RASHIS[house_sign_idx],
        'lord': lord,
        'lord_sign': chart.planets[lord].rashi,
        'arudha_sign': RASHIS[arudha_idx],
        'arudha_house_from_lagna': ((arudha_idx - asc_idx) % 12) + 1,
    }


def _arudha_layer(chart: ChartData, rulerships: dict) -> dict:
    return {
        'AL': _arudha_for_house(chart, rulerships, 1),
        'A2': _arudha_for_house(chart, rulerships, 2),
        'A7': _arudha_for_house(chart, rulerships, 7),
        'A10': _arudha_for_house(chart, rulerships, 10),
        'note': 'Arudha is used for perceived/image manifestation, not inner essence.',
    }


def _topic_vargas(vargas: dict) -> dict:
    results = {}
    for varga_id in TIER2_VARGAS:
        data = vargas.get(varga_id)
        if not data:
            continue
        meta = VARGA_META.get(varga_id, {})
        results[varga_id] = {
            'name': data.get('name'),
            'purpose': data.get('purpose'),
            'plain_english': meta.get('plain_english'),
            'status': meta.get('status'),
            'ai_use_rule': 'topic-specific refinement only; do not let this override D1 or dasha',
            'signs': data.get('signs', {}),
            'summary': data.get('reading', {}).get('summary', ''),
        }
    return results


def _scored_yogas(strengths: dict, conditions: dict, current_dasha: dict) -> list[dict]:
    active_lords = {period.get('lord') for period in current_dasha.values() if isinstance(period, dict) and period.get('lord')}
    scored = []
    for yoga in strengths.get('notable_yogas', []):
        planets = yoga.get('planets', [])
        planet_scores = []
        for planet in planets:
            condition = conditions.get(planet, {})
            score = 1
            if condition.get('dignity') in {'exalted', 'moolatrikona', 'own_sign'}:
                score += 2
            if condition.get('house') in KENDRA_HOUSES or condition.get('house') in TRIKONA_HOUSES:
                score += 1
            if planet in active_lords:
                score += 2
            planet_scores.append({'planet': planet, 'support_score': score, 'active_by_dasha': planet in active_lords})
        scored.append({
            **yoga,
            'evidence_score': sum(item['support_score'] for item in planet_scores),
            'planet_evidence': planet_scores,
            'rule': 'Higher score means stronger evidence; never promise fixed outcomes.',
        })
    return sorted(scored, key=lambda item: item.get('evidence_score', 0), reverse=True)


def _transit_triggers(chart: ChartData, as_of: date) -> dict:
    transits = calculate_transits(chart, as_of)
    return {
        name: {
            **transit_to_dict(transits[name]),
            'use_rule': 'Present/near-term activation over the dasha baseline, not a standalone prediction.',
        }
        for name in TRANSIT_FOCUS
        if name in transits
    }


def _avastha_for_degree(degree: float) -> str:
    if degree < 6:
        return 'bala/infant'
    if degree < 12:
        return 'kumara/youthful'
    if degree < 18:
        return 'yuva/mature'
    if degree < 24:
        return 'vriddha/aged'
    return 'mrita/exhausted'


def _avasthas(chart: ChartData) -> dict:
    return {
        name: {
            'degree_in_sign': round(planet.degree_in_sign, 4),
            'avastha': _avastha_for_degree(planet.degree_in_sign),
            'status': 'simple degree-state heuristic; use cautiously',
        }
        for name, planet in chart.planets.items()
        if name not in {'Rahu', 'Ketu'}
    }


def _panchanga_birth_tone(chart: ChartData) -> dict:
    birth_date = date.fromisoformat(chart.birth_date)
    sun_lon = chart.planets['Sun'].longitude
    moon_lon = chart.planets['Moon'].longitude
    elongation = (moon_lon - sun_lon) % 360
    tithi_index = min(30, floor(elongation / 12) + 1)
    paksha = 'Shukla/waxing' if tithi_index <= 15 else 'Krishna/waning'
    yoga_index = min(27, floor(((sun_lon + moon_lon) % 360) / (360 / 27)) + 1)
    karana_index = min(60, floor(elongation / 6) + 1)
    return {
        'vara': VARA_NAMES[birth_date.weekday()],
        'tithi_index': tithi_index,
        'paksha': paksha,
        'yoga_index': yoga_index,
        'karana_index': karana_index,
        'status': 'birth temperament flavor; secondary to D1/dasha',
    }


def _soft_remedial_guidance(baseline_focus: dict) -> list[str]:
    return [
        'Use remedies as behavioral/spiritual alignment, not fear-based correction.',
        'Prefer simple practices: disciplined routine for Saturn, study/teaching for Jupiter, beauty/harmony for Venus, skillful speech for Mercury, courage through constructive action for Mars, healthy self-expression for Sun, emotional regulation for Moon.',
        'Never prescribe expensive rituals, medical claims, or guaranteed outcomes in the automated reading.',
    ]


def build_baseline_grid_v2(
    chart: ChartData,
    rulerships: dict,
    kp,
    vargas: dict,
    current_dasha: dict,
    strengths: dict,
    jaimini_snapshot: dict,
    as_of: date,
) -> dict:
    """Build the weighted Jyotish baseline grid for premium Life Map readings."""
    conditions = _planet_condition_grid(chart, rulerships, kp, vargas)
    tier_1 = {
        'lagna_triad': {
            'lagna': _safe_asc_nakshatra(chart),
            'lagna_lord': _safe_planet_dict(chart, RASHI_LORDS[chart.ascendant.rashi_index]),
            'moon': _safe_planet_dict(chart, 'Moon'),
            'sun': _safe_planet_dict(chart, 'Sun'),
            'rule': 'Identity begins from Lagna/Lagna lord, then Moon, then Sun.',
        },
        'planet_condition_grid': conditions,
        'nakshatra_layer': _nakshatra_layer(chart, current_dasha),
        'dasha_lord_condition': _dasha_lord_condition(chart, current_dasha, conditions),
        'house_strengths': _house_strengths(
            chart,
            rulerships,
            strengths.get('ashtakavarga_summary', {}),
            strengths.get('shadbala_summary', {}),
        ),
        'aspect_quality': _aspect_quality(chart),
    }
    tier_2 = {
        'arudha': _arudha_layer(chart, rulerships),
        'expanded_jaimini': {
            'all_karakas': jaimini_snapshot.get('all_karakas', {}),
            'karakamsa': jaimini_snapshot.get('karakamsa', {}),
            'rashi_drishti': get_jaimini_sign_aspects(chart.planets),
            'rule': 'Role-based refinement. Do not let Jaimini override D1/dasha.',
        },
        'topic_vargas': _topic_vargas(vargas),
        'scored_yogas': _scored_yogas(strengths, conditions, current_dasha),
        'transit_triggers': _transit_triggers(chart, as_of),
    }
    tier_3 = {
        'avasthas': _avasthas(chart),
        'panchanga_birth_tone': _panchanga_birth_tone(chart),
        'upagraha_status': {
            'implemented': False,
            'rule': 'Do not use Upagrahas or special lagnas in customer readings until formulas are verified by QA.',
        },
        'soft_remedial_guidance': _soft_remedial_guidance(tier_1),
    }
    return {
        'version': 'baseline_grid_v2',
        'weighting_rule': 'Tier 1 is core evidence; Tier 2 is topic-specific refinement; Tier 3 is cautious/internal unless explicitly promoted after QA.',
        'tier_1': tier_1,
        'tier_2': tier_2,
        'tier_3': tier_3,
    }
