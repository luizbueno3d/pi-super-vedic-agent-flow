"""Pi-agentic chart context contract tests."""

import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

_TEST_DB_DIR = tempfile.TemporaryDirectory()
os.environ.setdefault('VEDIC_ASTRO_DB_PATH', str(Path(_TEST_DB_DIR.name) / 'profiles.db'))

from engine.ephemeris import calculate_chart
from engine.pi_context import build_pi_chart_context
from api import main as api_main
from fastapi.testclient import TestClient


def _fixture_chart():
    return calculate_chart(
        1982, 3, 15, 15, 55,
        -23.5505, -46.6333,
        name='Luiz',
        place='Sao Paulo, Brazil',
        tz_offset=-3.0,
    )


class PiChartContextContractTests(unittest.TestCase):
    def test_build_pi_chart_context_exposes_stable_top_level_contract(self):
        context = build_pi_chart_context(_fixture_chart(), as_of=date(2026, 7, 1))

        self.assertEqual(context['meta']['schema_version'], 'pi-vedic-context/v1')
        self.assertEqual(context['meta']['calculation_mode'], 'deterministic')
        self.assertEqual(context['meta']['ayanamsa']['name'], 'Lahiri')
        self.assertEqual(set(context.keys()), {
            'meta',
            'birth_data',
            'natal',
            'divisional_charts',
            'timing',
            'router_hints',
        })

    def test_build_pi_chart_context_preserves_known_fixture_facts_for_router(self):
        context = build_pi_chart_context(_fixture_chart(), as_of=date(2026, 7, 1))

        self.assertEqual(context['birth_data']['name'], 'Luiz')
        self.assertEqual(context['birth_data']['place'], 'Sao Paulo, Brazil')
        self.assertEqual(context['natal']['ascendant']['rashi'], 'Cancer')
        self.assertEqual(context['natal']['ascendant']['nakshatra'], 'Pushya')
        self.assertEqual(context['natal']['planets']['Moon']['rashi'], 'Scorpio')
        self.assertEqual(context['natal']['planets']['Moon']['nakshatra'], 'Anuradha')
        self.assertEqual(context['divisional_charts']['D9']['signs']['Moon'], 'Libra')
        self.assertIn('Venus', context['timing']['vimshottari']['timeline_by_lord'])
        self.assertIn('Moon', context['router_hints']['active_planets'])
        self.assertIn('dasha/venus', context['router_hints']['priority_skill_tags'])

    def test_pi_chart_context_endpoint_builds_same_contract_from_birth_data(self):
        client = TestClient(api_main.app)
        client.cookies.set(api_main.AUTH_COOKIE_NAME, api_main._auth_cookie_value())

        response = client.post('/pi/chart-context', json={
            'name': 'Luiz',
            'year': 1982,
            'month': 3,
            'day': 15,
            'hour': 15,
            'minute': 55,
            'latitude': -23.5505,
            'longitude': -46.6333,
            'place': 'Sao Paulo, Brazil',
            'tz_offset': -3.0,
            'as_of': '2026-07-01',
        })

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload['meta']['schema_version'], 'pi-vedic-context/v1')
        self.assertEqual(payload['natal']['ascendant']['rashi'], 'Cancer')
        self.assertEqual(payload['divisional_charts']['D9']['signs']['Moon'], 'Libra')


if __name__ == '__main__':
    unittest.main()
