"""Deterministic Cosmic Compass relocation/travel-fit snapshot builder.

Cosmic Compass is an advanced module layered after the Life Map product. It keeps
planetary longitudes and the birth moment fixed, then recalculates the local
Ascendant and house delivery for a destination. AI can later explain this
snapshot, but this module owns the factual evidence and scoring.
"""

from __future__ import annotations

from datetime import date

from .commercial_reading import (
    _critical_condition_flags,
    _current_dasha_at,
    _planet_dict,
    _profile_snapshot,
)
from .dasha import calculate_mahadasha, get_starting_dasha
from .ephemeris import ChartData, calculate_chart
from .kp import calculate_kp_bhava_chalit, kp_to_dict
from .yogas import calculate_house_rulerships
from .baseline_grid import build_baseline_grid_v2

PRODUCT_CODE = 'cosmic_compass'
TEMPLATE_VERSION = 'cosmic_compass_v1'

SUPPORTED_LOCALES = {'en', 'pt-BR'}

INTENTION_RULES = {
    'career': {
        'label': 'Career / public work',
        'houses': {10: 1.0, 6: 0.75, 11: 0.75, 2: 0.5},
        'planets': {'Sun', 'Saturn', 'Mars', 'Mercury'},
    },
    'love_relationships': {
        'label': 'Love / relationships',
        'houses': {7: 1.0, 5: 0.75, 2: 0.5, 4: 0.5},
        'planets': {'Venus', 'Moon', 'Jupiter'},
    },
    'spiritual_growth': {
        'label': 'Spiritual growth',
        'houses': {9: 1.0, 12: 0.9, 8: 0.65, 5: 0.5},
        'planets': {'Jupiter', 'Ketu', 'Saturn', 'Moon'},
    },
    'home_belonging': {
        'label': 'Home / belonging',
        'houses': {4: 1.0, 2: 0.7, 12: 0.4, 7: 0.4},
        'planets': {'Moon', 'Venus', 'Jupiter'},
    },
    'study_teaching': {
        'label': 'Study / teaching',
        'houses': {5: 0.85, 9: 1.0, 3: 0.55, 10: 0.45},
        'planets': {'Mercury', 'Jupiter', 'Sun'},
    },
    'healing_retreat': {
        'label': 'Healing / retreat',
        'houses': {12: 1.0, 8: 0.75, 6: 0.55, 4: 0.45},
        'planets': {'Moon', 'Ketu', 'Saturn', 'Jupiter'},
    },
}

FRICTION_PLANETS = {'Mars', 'Saturn', 'Rahu', 'Ketu'}


def _locale(locale: str | None) -> str:
    return locale if locale in SUPPORTED_LOCALES else 'en'


def _destination(destination: dict) -> dict:
    if not destination:
        raise ValueError('destination is required')
    name = str(destination.get('name') or '').strip()
    if not name:
        raise ValueError('destination.name is required')
    lat = destination.get('latitude')
    lon = destination.get('longitude')
    if lat is None or lon is None:
        raise ValueError('destination latitude and longitude are required')
    return {
        'name': name,
        'latitude': float(lat),
        'longitude': float(lon),
        'country': destination.get('country'),
    }


def _birth_parts(chart: ChartData, profile: dict | None) -> tuple[int, int, int, int, int, float]:
    birth_date = (profile or {}).get('birth_date') or chart.birth_date
    birth_time = (profile or {}).get('birth_time') or chart.birth_time
    year, month, day = [int(part) for part in birth_date.split('-')]
    hour, minute = [int(part) for part in birth_time.split(':')[:2]]
    tz_offset = float((profile or {}).get('tz_offset') if (profile or {}).get('tz_offset') is not None else -3.0)
    return year, month, day, hour, minute, tz_offset


def _natal_highlights(chart: ChartData) -> dict:
    return {
        'Ascendant': _planet_dict(chart.ascendant),
        'Sun': _planet_dict(chart.planets['Sun']),
        'Moon': _planet_dict(chart.planets['Moon']),
    }


def _relocated_chart_dict(natal_chart: ChartData, relocated_chart: ChartData, intention_houses: set[int]) -> dict:
    planet_houses = {name: planet.house for name, planet in relocated_chart.planets.items()}
    house_changes = []
    for name, planet in relocated_chart.planets.items():
        natal_house = natal_chart.planets[name].house
        if natal_house != planet.house:
            house_changes.append({
                'planet': name,
                'natal_house': natal_house,
                'destination_house': planet.house,
                'sign': planet.rashi,
            })
    activated = [
        {'planet': name, 'house': house, 'sign': relocated_chart.planets[name].rashi}
        for name, house in planet_houses.items()
        if house in intention_houses
    ]
    return {
        'ascendant': _planet_dict(relocated_chart.ascendant),
        'planet_houses': planet_houses,
        'house_changes': house_changes,
        'intention_house_activations': activated,
    }


def _current_dasha(chart: ChartData, as_of: date) -> dict:
    moon_lon = chart.planets['Moon'].longitude
    birth_date = date.fromisoformat(chart.birth_date)
    return {
        'starting_dasha': get_starting_dasha(moon_lon)[0],
        **_current_dasha_at(calculate_mahadasha(birth_date, moon_lon), as_of),
    }


def _score(relocated_chart: ChartData, current_dasha: dict, critical_flags: list[dict], rule: dict) -> dict:
    houses = rule['houses']
    focus_houses = set(houses.keys())
    rule_planets = rule['planets']

    support_points = 0.0
    support_evidence = []
    for planet_name in rule_planets:
        planet = relocated_chart.planets.get(planet_name)
        if not planet:
            continue
        weight = houses.get(planet.house)
        if weight:
            points = 22 * weight
            support_points += points
            support_evidence.append(f'{planet_name} activates destination H{planet.house}')

    friction_points = 0.0
    friction_evidence = []
    for planet_name in FRICTION_PLANETS:
        planet = relocated_chart.planets.get(planet_name)
        if not planet:
            continue
        weight = houses.get(planet.house)
        if weight:
            points = 14 * weight
            friction_points += points
            friction_evidence.append(f'{planet_name} adds pressure in destination H{planet.house}')

    for flag in critical_flags:
        planet = relocated_chart.planets.get(flag.get('planet'))
        if planet and planet.house in focus_houses:
            friction_points += 6
            friction_evidence.append(f"{flag.get('planet')} {flag.get('condition')} needs careful handling in H{planet.house}")

    timing_points = 0.0
    timing_evidence = []
    for level in ('mahadasha', 'antardasha', 'pratyantardasha'):
        lord = (current_dasha.get(level) or {}).get('lord')
        planet = relocated_chart.planets.get(lord) if lord else None
        if planet and planet.house in focus_houses:
            timing_points += {'mahadasha': 24, 'antardasha': 16, 'pratyantardasha': 8}[level]
            timing_evidence.append(f'{level} lord {lord} activates destination H{planet.house}')

    support = min(100, round(support_points, 2))
    friction = min(100, round(friction_points, 2))
    timing = min(100, round(timing_points, 2))
    fit_score = max(0, min(100, round(50 + support * 0.45 + timing * 0.35 - friction * 0.35)))
    return {
        'fit_score': fit_score,
        'confidence': 'medium',
        'components': {
            'support': support,
            'friction': friction,
            'timing': timing,
        },
        'evidence': {
            'support': support_evidence,
            'friction': friction_evidence,
            'timing': timing_evidence,
        },
        'score_note': 'Fit is intention-specific. A high score means this place supports the selected theme; it is not a universal promise.',
    }


def _content(snapshot: dict) -> dict:
    destination = snapshot['destination']['name']
    intention = snapshot['intention_rule']['label']
    score = snapshot['score']
    relocated_asc = snapshot['relocated_chart']['ascendant']
    return {
        'title': 'Cosmic Compass',
        'subtitle': 'A Vedic astrology travel and relocation fit guide generated from deterministic chart calculations.',
        'sections': [
            {
                'code': 'destination_fit',
                'title': 'Destination Fit',
                'paragraphs': [
                    f'{destination} scores {score["fit_score"]}/100 for {intention}. This score combines support, friction, and current timing rather than treating the place as universally good or bad.'
                ],
                'bullets': [],
            },
            {
                'code': 'relocated_expression',
                'title': 'Relocated Chart Expression',
                'paragraphs': [
                    f'Using the same birth moment at the destination coordinates, the local Ascendant becomes {relocated_asc["rashi"]} in {relocated_asc["nakshatra"]} pada {relocated_asc["pada"]}.'
                ],
                'bullets': [f'{item["planet"]}: H{item["natal_house"]} -> H{item["destination_house"]}' for item in snapshot['relocated_chart']['house_changes'][:8]],
            },
            {
                'code': 'support_friction_timing',
                'title': 'Support, Friction, and Timing',
                'paragraphs': [],
                'bullets': (
                    [f'Support: {item}' for item in score['evidence']['support'][:4]]
                    + [f'Friction: {item}' for item in score['evidence']['friction'][:4]]
                    + [f'Timing: {item}' for item in score['evidence']['timing'][:4]]
                ),
            },
        ],
    }


def _markdown(content: dict) -> str:
    lines = [f"# {content['title']}", '', content['subtitle'], '']
    for section in content['sections']:
        lines.append(f"## {section['title']}")
        for paragraph in section.get('paragraphs', []):
            if paragraph:
                lines.extend([paragraph, ''])
        for bullet in section.get('bullets', []):
            lines.append(f'- {bullet}')
        lines.append('')
    return '\n'.join(lines).strip() + '\n'


def build_cosmic_compass_snapshot(
    chart: ChartData,
    profile: dict | None,
    destination: dict,
    intention: str,
    as_of: date | None = None,
    locale: str | None = 'en',
) -> dict:
    """Build a deterministic map-ready Cosmic Compass destination snapshot."""
    selected_locale = _locale(locale)
    selected_destination = _destination(destination)
    selected_intention = intention if intention in INTENTION_RULES else 'spiritual_growth'
    rule = INTENTION_RULES[selected_intention]
    as_of = as_of or date.today()

    year, month, day, hour, minute, tz_offset = _birth_parts(chart, profile)
    relocated_chart = calculate_chart(
        year,
        month,
        day,
        hour,
        minute,
        selected_destination['latitude'],
        selected_destination['longitude'],
        name=chart.name,
        place=selected_destination['name'],
        tz_offset=tz_offset,
    )

    current_dasha = _current_dasha(chart, as_of)
    rulerships = calculate_house_rulerships(chart.ascendant.rashi_index)
    natal_kp = calculate_kp_bhava_chalit(chart)
    vargas = {'D9': {}, 'D10': {}}
    baseline_grid = build_baseline_grid_v2(
        chart=chart,
        rulerships=rulerships,
        kp=natal_kp,
        vargas=vargas,
        current_dasha=current_dasha,
        strengths={},
        jaimini_snapshot={},
        as_of=as_of,
    )
    critical_flags = _critical_condition_flags({'baseline_grid_v2': baseline_grid, 'current_dasha': current_dasha})
    intention_houses = set(rule['houses'].keys())
    relocated_dict = _relocated_chart_dict(chart, relocated_chart, intention_houses)
    score = _score(relocated_chart, current_dasha, critical_flags, rule)

    snapshot = {
        'product_code': PRODUCT_CODE,
        'template_version': TEMPLATE_VERSION,
        'locale': selected_locale,
        'profile_snapshot': _profile_snapshot(chart, profile),
        'destination': selected_destination,
        'intention': selected_intention,
        'intention_rule': rule,
        'as_of': as_of.isoformat(),
        'natal_highlights': _natal_highlights(chart),
        'relocated_chart': relocated_dict,
        'current_dasha': current_dasha,
        'kp_bhava_chalit': kp_to_dict(calculate_kp_bhava_chalit(relocated_chart)),
        'critical_condition_flags': critical_flags,
        'score': score,
        'map_payload': {
            'center': {'latitude': selected_destination['latitude'], 'longitude': selected_destination['longitude']},
            'markers': [
                {
                    'kind': 'destination',
                    'label': selected_destination['name'],
                    'latitude': selected_destination['latitude'],
                    'longitude': selected_destination['longitude'],
                    'fit_score': score['fit_score'],
                }
            ],
        },
    }
    snapshot['ai_context'] = {
        'context_version': 'cosmic_compass_context_v1',
        'product_code': PRODUCT_CODE,
        'template_version': TEMPLATE_VERSION,
        'profile': snapshot['profile_snapshot'],
        'destination': selected_destination,
        'intention': selected_intention,
        'natal_highlights': snapshot['natal_highlights'],
        'relocated_chart': relocated_dict,
        'current_dasha': current_dasha,
        'critical_condition_flags': critical_flags,
        'score': score,
        'fact_guardrails': [
            'Use only facts in this cosmic_compass_context.',
            'Treat the relocated chart as a local expression of the natal chart, not a new birth chart.',
            'Explain both support and friction; do not promise outcomes or use fear-based travel warnings.',
        ],
    }
    content = _content(snapshot)
    snapshot['content_json'] = content
    snapshot['content_markdown'] = _markdown(content)
    return snapshot
