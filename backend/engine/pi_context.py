"""Pi-agentic chart context builder.

This module is the stable contract between the deterministic Vedic engine and the
Pi-agentic knowledge/orchestration layer. It does not calculate new astrology by
prompting; it packages deterministic engine outputs into one normalized payload.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from .ashtakavarga import calculate_sarva_ashtakavarga
from .aspects import aspect_to_dict, conjunction_to_dict, find_aspects, find_conjunctions
from .bhavat_bhavam import get_all_bhavat_bhavam, get_planet_bhavat_bhavam, get_planet_house_from_house_analysis
from .charts import get_varga_signs
from .dasha import (
    calculate_antardasha,
    calculate_mahadasha,
    calculate_pratyantardasha,
    dasha_to_dict,
    get_starting_dasha,
)
from .doshas import detect_all_doshas, dosha_to_dict
from .ephemeris import deg_to_dms, get_rashi_lord
from .jaimini import (
    calculate_chara_dasha,
    calculate_chara_karakas,
    calculate_jaimini_raja_yoga,
    calculate_karakamsa,
    get_jaimini_interpretation,
    get_jaimini_sign_aspects,
)
from .kp import calculate_kp_bhava_chalit, kp_to_dict
from .shadbala import calculate_shadbala
from .transits import build_transit_reading, calculate_transits, transit_to_dict
from .yogas import calculate_house_rulerships, detect_all_yogas, yoga_to_dict

CORE_PLANETS = ('Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu')
CORE_VARGAS = ('D1', 'D7', 'D9', 'D10', 'D12', 'D60')


def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def _as_of_date(as_of: date | str | None) -> date:
    if as_of is None:
        return date.today()
    if isinstance(as_of, date):
        return as_of
    return date.fromisoformat(as_of)


def _period_contains(period, target: date) -> bool:
    return period.start <= target <= period.end


def _period_to_dict(period, target: date | None = None) -> dict | None:
    if period is None:
        return None
    data = dasha_to_dict(period)
    if target is not None:
        data['is_active_as_of'] = _period_contains(period, target)
    return data


def _find_active_dasha_periods(mahadashas: list, target: date) -> dict[str, Any]:
    result = {'mahadasha': None, 'antardasha': None, 'pratyantardasha': None}
    for md in mahadashas:
        if not _period_contains(md, target):
            continue
        result['mahadasha'] = md
        for ad in calculate_antardasha(md):
            if not _period_contains(ad, target):
                continue
            result['antardasha'] = ad
            for pd in calculate_pratyantardasha(ad, md.years):
                if _period_contains(pd, target):
                    result['pratyantardasha'] = pd
                    break
            break
        break
    return result


def _planet_to_dict(planet) -> dict[str, Any]:
    return {
        'name': planet.name,
        'longitude': round(planet.longitude, 4),
        'rashi': planet.rashi,
        'rashi_index': planet.rashi_index,
        'rashi_lord': get_rashi_lord(planet.rashi_index),
        'nakshatra': planet.nakshatra,
        'pada': planet.pada,
        'house': planet.house,
        'retrograde': planet.retrograde,
        'degree_in_sign': round(planet.degree_in_sign, 4),
        'degree_formatted': deg_to_dms(planet.degree_in_sign),
    }


def _ascendant_to_dict(ascendant) -> dict[str, Any]:
    return {
        'rashi': ascendant.rashi,
        'rashi_index': ascendant.rashi_index,
        'rashi_lord': get_rashi_lord(ascendant.rashi_index),
        'nakshatra': ascendant.nakshatra,
        'pada': ascendant.pada,
        'longitude': round(ascendant.longitude, 4),
        'degree_in_sign': round(ascendant.degree_in_sign, 4),
        'degree_formatted': deg_to_dms(ascendant.degree_in_sign),
    }


def _houses_from_chart(chart) -> dict[str, Any]:
    houses: dict[str, Any] = {}
    asc_index = chart.ascendant.rashi_index
    for house_num in range(1, 13):
        rashi_index = (asc_index + house_num - 1) % 12
        occupants = [name for name, planet in chart.planets.items() if planet.house == house_num]
        houses[str(house_num)] = {
            'house': house_num,
            'rashi_index': rashi_index,
            'rashi_lord': get_rashi_lord(rashi_index),
            'occupants': occupants,
        }
    return houses


def _state_for_period(period_dict: dict, target_iso: str) -> str:
    if period_dict['end'] < target_iso:
        return 'past'
    if period_dict['start'] > target_iso:
        return 'future'
    return 'active'


def _mahadasha_timeline(mahadashas: list, target: date) -> list[dict[str, Any]]:
    target_iso = target.isoformat()
    timeline = []
    for index, md in enumerate(mahadashas):
        md_dict = _period_to_dict(md, target)
        md_dict['index'] = index
        md_dict['state_as_of'] = _state_for_period(md_dict, target_iso)
        timeline.append(md_dict)
    return timeline


def _timeline_by_lord(timeline: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {period['lord']: period for period in timeline}


def _safe_call(default, fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as exc:  # Keep Pi context robust; warnings surface the gap.
        return {'error': str(exc), 'fallback': default}


def _router_hints(chart, active_periods: dict, yogas: list[dict], doshas: list[dict], vargas: dict, transits: dict) -> dict[str, Any]:
    active_planets = []
    active_houses = set()
    skill_tags = []

    for key in ('mahadasha', 'antardasha', 'pratyantardasha'):
        period = active_periods.get(key)
        if not period:
            continue
        lord = period.lord
        active_planets.append(lord)
        skill_tags.append(f'dasha/{lord.lower()}')
        planet = chart.planets.get(lord)
        if planet and planet.house:
            active_houses.add(planet.house)
            skill_tags.append(f'planet/{lord.lower()}')
            skill_tags.append(f'house/{planet.house}')

    asc_lord = get_rashi_lord(chart.ascendant.rashi_index)
    moon = chart.planets.get('Moon')
    if asc_lord not in active_planets:
        active_planets.append(asc_lord)
    if moon and 'Moon' not in active_planets:
        active_planets.append('Moon')

    skill_tags.extend([
        f'ascendant/{chart.ascendant.rashi.lower()}',
        'varga/d9',
        'varga/d10',
        'timing/vimshottari',
    ])

    if yogas:
        skill_tags.append('yoga/core')
    if doshas:
        skill_tags.append('dosha/core')
    if transits:
        skill_tags.append('transit/core')

    warnings = []
    d60 = vargas.get('D60') if isinstance(vargas, dict) else None
    if d60:
        warnings.append('D60 is extremely birth-time sensitive; use only as a cautious refinement.')

    return {
        'dominant_topics': [],
        'active_planets': active_planets,
        'active_houses': sorted(active_houses),
        'priority_skill_tags': sorted(set(skill_tags)),
        'warnings': warnings,
    }


def build_pi_chart_context(chart, as_of: date | str | None = None) -> dict[str, Any]:
    """Build the normalized chart context consumed by Pi-agentic.

    The returned dict is JSON-serializable and intentionally schema-versioned.
    """
    target = _as_of_date(as_of)
    birth_date = date.fromisoformat(chart.birth_date)
    moon_lon = chart.planets['Moon'].longitude

    planets = {name: _planet_to_dict(planet) for name, planet in chart.planets.items()}
    houses = _houses_from_chart(chart)
    house_rulerships = calculate_house_rulerships(chart.ascendant.rashi_index)
    vargas = get_varga_signs(chart)
    mahadashas = calculate_mahadasha(birth_date, moon_lon)
    active_periods = _find_active_dasha_periods(mahadashas, target)
    timeline = _mahadasha_timeline(mahadashas, target)
    transits = calculate_transits(chart, target)
    transits_data = {name: transit_to_dict(transit) for name, transit in transits.items()}
    yogas = [yoga_to_dict(yoga) for yoga in detect_all_yogas(chart.planets, house_rulerships)]
    doshas = [dosha_to_dict(dosha) for dosha in detect_all_doshas(chart.planets)]

    natal = {
        'ascendant': _ascendant_to_dict(chart.ascendant),
        'planets': planets,
        'houses': houses,
        'house_rulerships': house_rulerships,
        'aspects': [aspect_to_dict(aspect) for aspect in find_aspects(chart.planets)],
        'conjunctions': [conjunction_to_dict(conjunction) for conjunction in find_conjunctions(chart.planets)],
        'yogas': yogas,
        'doshas': doshas,
        'strength': {
            'shadbala': calculate_shadbala(chart.planets),
            'ashtakavarga': calculate_sarva_ashtakavarga(chart.planets, chart.ascendant.rashi_index),
        },
        'special_systems': {
            'kp': _safe_call({}, lambda: kp_to_dict(calculate_kp_bhava_chalit(chart))),
            'jaimini': {
                'karakas': _safe_call({}, calculate_chara_karakas, chart.planets),
                'karakamsa': _safe_call({}, lambda: calculate_karakamsa(calculate_chara_karakas(chart.planets), chart.planets)),
                'raja_yogas': _safe_call([], lambda: calculate_jaimini_raja_yoga(calculate_chara_karakas(chart.planets))),
                'sign_aspects': _safe_call({}, get_jaimini_sign_aspects, chart.planets),
                'chara_dasha': _safe_call({}, calculate_chara_dasha, chart.planets, chart.ascendant.rashi_index, birth_date),
                'interpretation': _safe_call('', lambda: get_jaimini_interpretation(calculate_chara_karakas(chart.planets))),
            },
            'bhavat_bhavam': {
                'all': _safe_call({}, get_all_bhavat_bhavam),
                'planet_bhavat_bhavam': _safe_call({}, get_planet_bhavat_bhavam, chart.planets, {}),
                'planet_house_from_house': _safe_call([], get_planet_house_from_house_analysis, chart.planets),
            },
        },
    }

    divisional_charts = {'D1': {'signs': {'Asc': chart.ascendant.rashi, **{name: p['rashi'] for name, p in planets.items()}}}}
    for key in CORE_VARGAS:
        if key == 'D1':
            continue
        if key in vargas:
            divisional_charts[key] = vargas[key]

    active_serialized = {
        key: _period_to_dict(period, target)
        for key, period in active_periods.items()
        if period is not None
    }

    timing = {
        'vimshottari': {
            'starting_dasha': get_starting_dasha(moon_lon)[0],
            'current': active_serialized,
            'timeline': timeline,
            'timeline_by_lord': _timeline_by_lord(timeline),
        },
        'transits': transits_data,
        'transit_reading': build_transit_reading(chart, transits),
    }

    return {
        'meta': {
            'schema_version': 'pi-vedic-context/v1',
            'generated_at': _iso_now(),
            'calculation_mode': 'deterministic',
            'ayanamsa': {
                'name': 'Lahiri',
                'value': round(chart.ayanamsa, 6),
            },
            'source': {
                'engine': 'super-vedic-backend',
                'profile_id': None,
                'as_of': target.isoformat(),
            },
        },
        'birth_data': {
            'name': chart.name,
            'date': chart.birth_date,
            'time': chart.birth_time,
            'place': chart.birth_place,
            'latitude': chart.latitude,
            'longitude': chart.longitude,
            'tz_offset': None,
            'time_confidence': 'exact',
        },
        'natal': natal,
        'divisional_charts': divisional_charts,
        'timing': timing,
        'router_hints': _router_hints(chart, active_periods, yogas, doshas, divisional_charts, transits_data),
    }
