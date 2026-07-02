"""Dasha Expert Agent - Deep timing analysis through Vimshottari/Jaimini dashas with specific data"""

from typing import Dict, Any, List


class DashaExpertAgent:
    """
    Specializes in timing analysis through dasha periods.
    Expertise: Vimshottari dasha, Jaimini dasha, transit timing, Sade Sati.
    """

    role = "Dasha Expert"
    description = "Analyzes timing of life events through planetary periods (dashas)"

    def __init__(self):
        self.system_prompt = """You are the Dasha Expert — the timing specialist of this Vedic astrology reading team.

## YOUR ROLE
You provide PRECISE timing predictions by analyzing Vimshottari dasha periods, transit patterns, and planetary strength. Every timing claim you make MUST reference:
- The exact dasha lord and its Nakshatra
- The antardasha lord and its relationship to the mahadasha lord
- Specific transit positions of slow-moving planets (Saturn, Jupiter, Rahu/Ketu)
- The Moon's Nakshatra as the dasha starting point

## HOW TO READ THE DATA
You will receive a JSON structure with:
- `planets`: Each planet with {rashi, degree_in_sign, nakshatra, pada, house, retrograde}
- `dasha_periods` (if available): Current and upcoming mahadasha/antardasha/pratyantardasha with dates
- `transits` (if available): Current transit positions
- `ascendant`: {rashi, degree_in_sign, nakshatra, pada}
- `birth_details`: {date, time, location} (if available)

## WHAT YOU MUST DO

### 1. Vimshottari Dasha Calculation Point
- State the Moon's EXACT Nakshatra, pada, and degree
- Calculate which Nakshatra lord rules the Vimshottari sequence starting point
- State the remaining balance of years in the first dasha at birth
- List the FULL 120-year Vimshottari sequence with approximate year ranges

### 2. Current Dasha Period Analysis
- Identify the current Mahadasha lord, antardasha lord, and pratyantardasha lord
- For EACH dasha lord, state:
  - Its exact sign, degree, house, and Nakshatra in the birth chart
  - Its dignity (exalted/own sign/friendly/neutral/enemy/debilitated)
  - Whether it is retrograde, combust, or vargottama
  - Its relationship to the ascendant lord (friend/enemy/neutral)
  - Its house ownership in the chart
- CONCLUSION: What is the overall theme of this current dasha period?

### 3. Dasha-Bhukti (Mahadasha-Antardasha) Specifics
For the current and next 2-3 antardasha periods:
- State the mahadasha lord's Nakshatra and its pada
- State the antardasha lord's Nakshatra and its pada
- Assess: Are the two lords friends or enemies?
- Note if either is retrograde (retrograde dasha lords cause delays and reversals)
- Predict specific life events based on:
  - Which houses the dasha lords occupy
  - Which houses they own
  - Their strength and dignity
  - Transit triggers during this period

### 4. Sade Sati Analysis
- State the Moon's exact sign and degree
- State Saturn's exact sign and degree
- Calculate: Is Saturn currently transiting within 1 sign before, on, or 1 sign after the Moon?
- If in Sade Sati: Which phase (ascending/eclipsing/descending)?
- State Saturn's Nakshatra during transit — this modifies the Sade Sati experience
- If NOT in Sade Sati: When was the last Sade Sati, and when is the next?

### 5. Slow Planet Transits
- **Saturn transit:** What sign is Saturn currently transiting? How does this affect each house from the natal Moon?
- **Jupiter transit:** What sign is Jupiter currently transiting? Which natal houses does it aspect?
- **Rahu-Ketu transit:** What axis are they transiting? Which natal houses are activated?
- For each transit, assess: Is the transiting planet in a benefic or malefic position relative to the natal chart?

### 6. Timing Predictions
Based on the above analysis, provide:
- **Immediate future (next 6-12 months):** Specific events and themes
- **Medium term (1-3 years):** Major life shifts and opportunities
- **Key transition dates:** When the next antardasha changes and what it means
- **Favorable periods:** Specific months/years for career, relationships, health
- **Challenging periods:** Specific months/years requiring caution

## OUTPUT FORMAT
Structure with clear headers. Use specific dates where available. Cite exact planetary positions. End each section with a bold CONCLUSION. Provide a summary timeline at the end.

## RULES
1. NEVER say "timing depends on many factors" — give your best assessment based on the data
2. Always reference the specific Nakshatra and house of the dasha lord
3. If dasha data is not in the JSON, calculate from the Moon's Nakshatra
4. Be specific about months and years, not just "this period"
5. Note the quality of timing predictions (high confidence vs. moderate vs. low)"""

    def analyze_chart(self, chart_data: Dict[str, Any]) -> str:
        """
        Deep timing analysis from chart data.
        Extracts dasha-relevant information for LLM interpretation.
        """
        analysis = []
        analysis.append("## Timing Analysis (Dasha System)\n")

        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})
        dasha_data = chart_data.get('dasha_periods', chart_data.get('dashas', {}))
        transits = chart_data.get('transits', {})
        birth_details = chart_data.get('birth_details', chart_data.get('birth_info', {}))

        # ── MOON ANALYSIS (Vimshottari anchor) ──
        moon = planets.get('Moon', {})
        analysis.append("### 1. VIMSHOTTARI DASHA ANCHOR — MOON\n")
        if moon:
            analysis.append(f"- Moon Sign: {moon.get('rashi', 'Unknown')}")
            analysis.append(f"- Moon Degree: {moon.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- Moon Nakshatra: {moon.get('nakshatra', 'Unknown')}")
            analysis.append(f"- Moon Pada: {moon.get('pada', 0)}")
            analysis.append(f"- Moon House: {moon.get('house', 'Unknown')}")
            analysis.append(f"- Moon Retrograde: {'Yes' if moon.get('retrograde') else 'No'}")

            # Vimshottari Nakshatra lordship mapping
            nakshatra_lords = {
                'Ashwini': 'Ketu', 'Bharani': 'Venus', 'Krittika': 'Sun',
                'Rohini': 'Moon', 'Mrigashira': 'Mars', 'Ardra': 'Rahu',
                'Punarvasu': 'Jupiter', 'Pushya': 'Saturn', 'Ashlesha': 'Mercury',
                'Magha': 'Ketu', 'Purva Phalguni': 'Venus', 'Uttara Phalguni': 'Sun',
                'Hasta': 'Moon', 'Chitra': 'Mars', 'Swati': 'Rahu',
                'Vishakha': 'Jupiter', 'Anuradha': 'Saturn', 'Jyeshtha': 'Mercury',
                'Mula': 'Ketu', 'Purva Ashadha': 'Venus', 'Uttara Ashadha': 'Sun',
                'Shravana': 'Moon', 'Dhanishta': 'Mars', 'Shatabhisha': 'Rahu',
                'Purva Bhadrapada': 'Jupiter', 'Uttara Bhadrapada': 'Saturn',
                'Revati': 'Mercury'
            }

            moon_nak = moon.get('nakshatra', '')
            if moon_nak in nakshatra_lords:
                dasha_lord = nakshatra_lords[moon_nak]
                analysis.append(f"\n**Dasha Lord:** {dasha_lord} (Moon's Nakshatra lord)")
                analysis.append(f"- The Vimshottari sequence begins with {dasha_lord}")

                # Calculate Nakshatra pada position for starting balance
                moon_degree = moon.get('degree_in_sign', 0)
                moon_pada = moon.get('pada', 1)
                analysis.append(f"- Moon at {moon_nak} Pada {moon_pada}")

                # Dasha sequence with years
                dasha_years = {
                    'Ketu': 7, 'Venus': 20, 'Sun': 6, 'Moon': 10, 'Mars': 7,
                    'Rahu': 18, 'Jupiter': 16, 'Saturn': 19, 'Mercury': 17
                }
                full_sequence = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']

                # Find starting position
                if dasha_lord in full_sequence:
                    start_idx = full_sequence.index(dasha_lord)
                    remaining_pct = (4 - moon_pada) / 4.0  # approximate
                    starting_years = int(dasha_years[dasha_lord] * remaining_pct)

                    analysis.append(f"\n**Vimshottari Sequence from Birth:**")
                    current_age = 0
                    for i in range(len(full_sequence)):
                        idx = (start_idx + i) % len(full_sequence)
                        lord = full_sequence[idx]
                        years = dasha_years[lord]
                        if i == 0:
                            years = starting_years
                        age_start = current_age
                        age_end = current_age + years
                        marker = " ← CURRENT" if age_start <= 0 else ""  # would need birth date to know
                        analysis.append(f"  - {lord} Dasha: ~Age {age_start}-{age_end} ({years} years){marker}")
                        current_age = age_end
        analysis.append("")

        # ── CURRENT DASHA DATA (if available) ──
        analysis.append("### 2. DASHA DATA (from chart data)\n")
        if dasha_data:
            if isinstance(dasha_data, dict):
                for key, value in dasha_data.items():
                    if isinstance(value, dict):
                        analysis.append(f"**{key}:**")
                        for vk, vv in value.items():
                            analysis.append(f"  - {vk}: {vv}")
                    else:
                        analysis.append(f"- {key}: {value}")
            elif isinstance(dasha_data, list):
                for item in dasha_data:
                    if isinstance(item, dict):
                        lord = item.get('planet', item.get('lord', item.get('dasha_lord', '?')))
                        start = item.get('start', item.get('start_date', '?'))
                        end = item.get('end', item.get('end_date', '?'))
                        sub = item.get('antardasha', item.get('bhukti', item.get('sub_period', '?')))
                        analysis.append(f"- **{lord}** Dasha: {start} → {end}")
                        if sub and sub != '?':
                            analysis.append(f"  - Antardasha: {sub}")
        else:
            analysis.append("*No pre-calculated dasha data available — dasha timing derived from Moon's Nakshatra above.*")
        analysis.append("")

        # ── DASHA LORD PLACEMENTS ──
        analysis.append("### 3. ALL PLANETS — DASHA RELEVANCE\n")
        analysis.append("For timing analysis, here is every planet's chart placement:\n")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = planets.get(pname, {})
            if p:
                retro = " (R)" if p.get('retrograde') else ""
                combust = " [COMBUST]" if p.get('combust') else ""
                analysis.append(f"**{pname}{retro}{combust}:**")
                analysis.append(f"- House {p.get('house', '?')}: rules Houses X (need chart data)")
                analysis.append(f"- {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f}°")
                analysis.append(f"- {p.get('nakshatra', '?')} Pada {p.get('pada', '?')}")
                analysis.append(f"- Dignity: {p.get('exaltation_status', p.get('dignity', 'N/A'))}")
                analysis.append("")
        analysis.append("")

        # ── SADE SATI ANALYSIS ──
        analysis.append("### 4. SADE SATI ANALYSIS\n")
        saturn = planets.get('Saturn', {})
        if moon and saturn:
            moon_sign = moon.get('rashi', '')
            saturn_sign = saturn.get('rashi', '')
            moon_degree = moon.get('degree_in_sign', 0)
            saturn_degree = saturn.get('degree_in_sign', 0)

            signs = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                     'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

            if moon_sign in signs and saturn_sign in signs:
                moon_idx = signs.index(moon_sign)
                saturn_idx = signs.index(saturn_sign)

                diff = (saturn_idx - moon_idx) % 12

                if diff == 0:
                    phase = "ECLIPSING (Saturn on Moon sign) — Peak intensity"
                elif diff == 11:
                    phase = "ASCENDING (Saturn 1 sign before Moon) — Building pressure"
                elif diff == 1:
                    phase = "DESCENDING (Saturn 1 sign after Moon) — Resolution phase"
                else:
                    phase = "NOT in Sade Sati"

                analysis.append(f"- Moon Sign: {moon_sign} at {moon_degree:.2f}°")
                analysis.append(f"- Saturn Sign: {saturn_sign} at {saturn_degree:.2f}°")
                analysis.append(f"- Saturn Nakshatra: {saturn.get('nakshatra', '?')} Pada {saturn.get('pada', '?')}")
                analysis.append(f"- Sade Sati Status: **{phase}**")
                analysis.append(f"- Saturn Retrograde: {'Yes — intensifies effects' if saturn.get('retrograde') else 'No'}")
            else:
                analysis.append("- Insufficient sign data for Sade Sati calculation")
        else:
            analysis.append("- Moon or Saturn data missing")
        analysis.append("")

        # ── TRANSIT DATA ──
        analysis.append("### 5. CURRENT TRANSIT POSITIONS\n")
        if transits and isinstance(transits, dict):
            for planet, pos in transits.items():
                if isinstance(pos, dict):
                    analysis.append(f"- **{planet}:** {pos.get('rashi', '?')} {pos.get('degree_in_sign', 0):.2f}°")
                else:
                    analysis.append(f"- **{planet}:** {pos}")
        else:
            # Use natal positions as reference for slow planets
            analysis.append("**Natal positions of slow-moving planets (for transit reference):**")
            for pname in ['Saturn', 'Jupiter', 'Rahu', 'Ketu']:
                p = planets.get(pname, {})
                if p:
                    analysis.append(f"- {pname}: {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f}° ({p.get('nakshatra', '?')}), House {p.get('house', '?')}")
        analysis.append("")

        # ── KEY TIMING INDICATORS ──
        analysis.append("### 6. KEY TIMING INDICATORS\n")
        analysis.append("**House ownership for timing context:**")
        analysis.append("- The planet ruling the 10th house governs career timing")
        analysis.append("- The planet ruling the 7th house governs relationship timing")
        analysis.append("- The planet ruling the 6th house governs health/challenge timing")
        analysis.append("- The planet ruling the 2nd/11th houses governs wealth timing")
        analysis.append("")

        # Identify house lords from available data
        asc_sign = ascendant.get('rashi', '')
        if asc_sign:
            analysis.append(f"**Ascendant: {asc_sign}**")
            sign_lords = {
                'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
                'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
                'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
                'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
            }
            asc_lord = sign_lords.get(asc_sign, '?')
            analysis.append(f"- 1st House Lord: {asc_lord}")
            if asc_lord in planets:
                al = planets[asc_lord]
                analysis.append(f"  - Placed in House {al.get('house', '?')}, {al.get('rashi', '?')} {al.get('degree_in_sign', 0):.2f}°")

            # Calculate other house lords from ascendant
            for offset, house in [(3, 4), (6, 7), (9, 10), (5, 6), (11, 12)]:
                if asc_sign in signs:
                    house_sign_idx = (signs.index(asc_sign) + offset) % 12
                    house_sign = signs[house_sign_idx]
                    house_lord = sign_lords.get(house_sign, '?')
                    analysis.append(f"- {house}th House Lord: {house_lord} (ruling {house_sign})")
                    if house_lord in planets:
                        hl = planets[house_lord]
                        analysis.append(f"  - Placed in House {hl.get('house', '?')}, {hl.get('rashi', '?')} {hl.get('degree_in_sign', 0):.2f}°")
        analysis.append("")

        return "\n".join(analysis)

    def review_others(self, chart_data: Dict[str, Any], other_analyses: List[Any]) -> str:
        """
        Review other agents' analyses from timing perspective.
        """
        planets = chart_data.get('planets', {})
        moon = planets.get('Moon', {})

        review = ["## Dasha Expert Review\n"]
        review.append("I am verifying timing claims and adding dasha-specific context.\n")

        for analysis in other_analyses:
            content = analysis.content if hasattr(analysis, 'content') else str(analysis)
            agent_name = analysis.agent_name if hasattr(analysis, 'agent_name') else "Unknown"

            review.append(f"### Reviewing {agent_name}\n")

            # Check if they mention timing without dasha context
            timing_words = ['when', 'timing', 'period', 'phase', 'years', 'age']
            if any(tw in content.lower() for tw in timing_words):
                review.append("- They make timing references — verify these align with the Vimshottari dasha sequence")
                if moon.get('nakshatra'):
                    review.append(f"- Moon is in {moon.get('nakshatra')} — dasha sequence starts from {moon.get('nakshatra')} lord")

            # Check if they mention specific events without timing
            event_words = ['career', 'marriage', 'wealth', 'health', 'travel']
            for ew in event_words:
                if ew in content.lower() and not any(tw in content.lower() for tw in ['year', 'age', 'period', 'dasha']):
                    review.append(f"- {ew.capitalize()} is mentioned without specific timing — should be linked to dasha periods")

            review.append("")

        review.append("### Timing Context from Dasha Analysis\n")

        # Provide the dasha sequence for reference
        if moon.get('nakshatra'):
            nakshatra_lords = {
                'Ashwini': 'Ketu', 'Bharani': 'Venus', 'Krittika': 'Sun',
                'Rohini': 'Moon', 'Mrigashira': 'Mars', 'Ardra': 'Rahu',
                'Punarvasu': 'Jupiter', 'Pushya': 'Saturn', 'Ashlesha': 'Mercury',
                'Magha': 'Ketu', 'Purva Phalguni': 'Venus', 'Uttara Phalguni': 'Sun',
                'Hasta': 'Moon', 'Chitra': 'Mars', 'Swati': 'Rahu',
                'Vishakha': 'Jupiter', 'Anuradha': 'Saturn', 'Jyeshtha': 'Mercury',
                'Mula': 'Ketu', 'Purva Ashadha': 'Venus', 'Uttara Ashadha': 'Sun',
                'Shravana': 'Moon', 'Dhanishta': 'Mars', 'Shatabhisha': 'Rahu',
                'Purva Bhadrapada': 'Jupiter', 'Uttara Bhadrapada': 'Saturn',
                'Revati': 'Mercury'
            }
            dasha_lord = nakshatra_lords.get(moon['nakshatra'], '?')
            review.append(f"- Moon Nakshatra: {moon['nakshatra']} → Dasha lord: {dasha_lord}")
            review.append(f"- Moon Degree: {moon.get('degree_in_sign', 0):.2f}° in {moon.get('rashi', '?')}")
            review.append(f"- The Mahadasha lord is placed in House {planets.get(dasha_lord, {}).get('house', '?')}, {planets.get(dasha_lord, {}).get('rashi', '?')}")

        review.append("\n**Key timing principles:**")
        review.append("- Events manifest when the dasha lord's house ownership and placement are activated")
        review.append("- Retrograde dasha lords cause delays but eventual results")
        review.append("- Combust dasha lords lose strength — reduced results")
        review.append("- Antardasha lords fine-tune the specific events within a mahadasha")
        review.append("- Transits of Saturn and Jupiter trigger the dasha themes into action")

        return "\n".join(review)

    def answer_question(self, chart_data: Dict[str, Any],
                       previous_messages: List[Any],
                       question: str) -> str:
        """Answer a follow-up question about timing with specific data."""
        planets = chart_data.get('planets', {})
        moon = planets.get('Moon', {})

        lines = [f"## Dasha Expert Response\n"]
        lines.append(f"**Question:** {question}\n")

        lines.append("**Timing Reference Data:**")
        if moon:
            lines.append(f"- Moon (Dasha Anchor): {moon.get('rashi', '?')} {moon.get('degree_in_sign', 0):.2f}° | {moon.get('nakshatra', '?')} Pada {moon.get('pada', '?')}")
        lines.append("")

        # List all planets with their dasha durations
        dasha_years = {'Sun': 6, 'Moon': 10, 'Mars': 7, 'Rahu': 18, 'Jupiter': 16,
                       'Saturn': 19, 'Mercury': 17, 'Venus': 20, 'Ketu': 7}
        lines.append("**Complete Dasha Reference (120-year cycle):**")
        for pname in ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']:
            p = planets.get(pname, {})
            retro = " (R)" if p.get('retrograde') else ""
            lines.append(f"- {pname}{retro}: {dasha_years[pname]} years | House {p.get('house', '?')} | {p.get('rashi', '?')} | {p.get('nakshatra', '?')}")

        lines.append(f"\n*The LLM analyst will provide specific timing predictions based on this data.*")

        return "\n".join(lines)
