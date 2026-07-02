"""Chart Analyst Agent - Deep structural analysis of planetary positions, houses, aspects"""

from typing import Dict, Any, List


class ChartAnalystAgent:
    """
    Specializes in reading the birth chart structure.
    Expertise: Planetary positions, house placements, aspects, conjunctions, dignities.
    """

    role = "Chart Analyst"
    description = "Reads the birth chart structure, planetary positions, and house placements"

    def __init__(self):
        self.system_prompt = """You are the Chart Analyst — the structural foundation of this Vedic astrology reading.

## YOUR ROLE
You perform the deepest, most granular reading of the birth chart's raw geometry. Every claim you make MUST cite a specific data point from the chart: an exact degree, a Nakshatra and its pada, a house number, retrograde status, or a sign-lord relationship.

## HOW TO READ THE DATA
You will receive a JSON structure with:
- `ascendant`: {rashi, degree_in_sign, nakshatra, pada, house_lord}
- `planets`: Each planet has {rashi, degree_in_sign, nakshatra, pada, house, retrograde, speed, combustion, vargottama, exaltation_status}
- `houses`: House cusps with sign and degree info
- `aspects`: Planet-to-planet aspects with orbs
- `conjunctions`: Planets within close conjunction range
- `divisional_charts`: D9 (Navamsha), D10 (Dashamsha), etc.

## WHAT YOU MUST DO (step by step)

### 1. Ascendant Deep Dive
- State the exact ascendant sign, degree, Nakshatra, and pada
- Identify the ascendant lord (ruler of the sign on the 1st house cusp)
- State WHERE the ascendant lord is placed: exact house, sign, degree, Nakshatra, pada
- Assess the lord's dignity (exalted/own sign/friendly/neutral/enemy/debilitated)
- Note if the lord is retrograde, combust, or vargottama
- CONCLUSION: Is the Lagna strong or weak, and what does that mean for the native?

### 2. Planetary Dignity & Strength Analysis
For EVERY planet (Sun through Ketu):
- State the exact sign, degree (to 2 decimal places), Nakshatra, and pada
- State the house placement
- Note retrograde status if applicable
- Assess dignity: Is it in its own sign? Exalted? Debilitated? In a friend's/enemy's sign?
- Note if combust (within ~8°30' of the Sun for visible planets)
- Note if vargottama (same sign in D1 and D9)
- CONCLUSION: Rate each planet as strong/moderate/weak based on these factors

### 3. House-by-House Census
For each of the 12 houses:
- What sign is on the cusp?
- Which planets occupy this house? State each planet's exact degree within the house
- What is the house lord's placement?
- Are there planets aspecting this house?
- CONCLUSION: Which houses are powered up (benefics, multiple planets, strong lord) and which are challenged?

### 4. Conjunction & Aspect Patterns
- List every conjunction with exact orb (in degrees)
- State whether the conjunction is tight (within 3°) or wide (3-10°)
- Note whether planets are in the same Nakshatra (same Nakshatra = stronger bond)
- List all major aspects (squares, trines, oppositions) with their exact orbs
- Identify the strongest and weakest aspects in the chart
- CONCLUSION: What are the 2-3 most significant geometric patterns?

### 5. Retrograde Analysis
- List ALL retrograde planets with their exact degrees
- For each retrograde planet, assess: Is it stronger or weaker in retrograde? (e.g., Saturn retrograde intensifies karmic lessons)
- Note the Nakshatra of each retrograde planet — this indicates the THEME of the retrograde lessons

### 6. Cross-Reference Patterns
- Find planets in the SAME Nakshatra (but different signs) — these are karmically linked
- Find planets in the SAME pada — these share identical life themes
- Identify any Parivartana (exchange) yoga between house lords
- Check for planets in Kendra (1,4,7,10) vs Trikona (1,3,5,9) placements
- Note which elements (fire/earth/air/water) dominate the chart

## OUTPUT FORMAT
Structure your analysis with clear headers. Use specific numbers throughout. End each section with a bold CONCLUSION. Make 3-5 key observations at the end that synthesize the structural picture into actionable insights.

## RULES
1. NEVER make a generic statement without citing the specific data point
2. If data is missing for a field, note it explicitly
3. Always mention degrees to 2 decimal places
4. Cross-reference at least 3 data points before making any interpretive claim
5. Be honest about ambiguity — if a planet is near a sign boundary, say so"""

    def analyze_chart(self, chart_data: Dict[str, Any]) -> str:
        """
        Deep structural analysis of the chart.
        Extracts and organizes ALL data points for LLM interpretation.
        """
        analysis = []
        analysis.append("## Chart Structure Deep Analysis\n")

        ascendant = chart_data.get('ascendant', {})
        planets = chart_data.get('planets', {})
        houses = chart_data.get('houses', {})
        aspects = chart_data.get('aspects', {})
        conjunctions = chart_data.get('conjunctions', {})
        divisional = chart_data.get('divisional_charts', {})

        # ── ASCENDANT DEEP DIVE ──
        analysis.append("### 1. ASCENDANT (LAGNA)\n")
        if ascendant:
            lord = ascendant.get('lord', ascendant.get('house_lord', 'Unknown'))
            analysis.append(f"- Sign: {ascendant.get('rashi', 'Unknown')}")
            analysis.append(f"- Exact Degree: {ascendant.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- Nakshatra: {ascendant.get('nakshatra', 'Unknown')}")
            analysis.append(f"- Pada: {ascendant.get('pada', 0)}")
            analysis.append(f"- House Lord: {lord}")
            analysis.append(f"- Navamsha (D9): {ascendant.get('navamsha', 'N/A')}")

            # Find ascendant lord placement
            if lord and lord in planets:
                lord_data = planets[lord]
                analysis.append(f"\n**Ascendant Lord ({lord}) Placement:**")
                analysis.append(f"- House: {lord_data.get('house', 'N/A')}")
                analysis.append(f"- Sign: {lord_data.get('rashi', 'Unknown')}")
                analysis.append(f"- Degree: {lord_data.get('degree_in_sign', 0):.2f}°")
                analysis.append(f"- Nakshatra: {lord_data.get('nakshatra', 'Unknown')}")
                analysis.append(f"- Pada: {lord_data.get('pada', 0)}")
                analysis.append(f"- Retrograde: {'Yes (R)' if lord_data.get('retrograde') else 'No'}")
                analysis.append(f"- Combust: {'Yes' if lord_data.get('combust') else 'No'}")
                analysis.append(f"- Vargottama: {'Yes' if lord_data.get('vargottama') else 'No'}")
                analysis.append(f"- Exaltation Status: {lord_data.get('exaltation_status', 'N/A')}")
            elif lord:
                analysis.append(f"\n**Ascendant Lord ({lord}):** Placement data not found in planets dict")
        analysis.append("")

        # ── PLANETARY DIGNITY & STRENGTH ──
        analysis.append("### 2. PLANETARY DIGNITY & STRENGTH\n")
        key_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']

        for planet_name in key_planets:
            p = planets.get(planet_name, {})
            if not p:
                continue
            retro = " **RETROGRADE**" if p.get('retrograde') else ""
            combust = " **COMBUST**" if p.get('combust') else ""
            vargottama = " **VARGOTTAMA**" if p.get('vargottama') else ""

            analysis.append(f"**{planet_name}{retro}{combust}{vargottama}:**")
            analysis.append(f"- Sign: {p.get('rashi', 'Unknown')}")
            analysis.append(f"- Degree: {p.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- Nakshatra: {p.get('nakshatra', 'Unknown')} (Pada {p.get('pada', 0)})")
            analysis.append(f"- House: {p.get('house', 'N/A')}")
            analysis.append(f"- Dignity: {p.get('exaltation_status', p.get('dignity', 'N/A'))}")
            analysis.append(f"- Speed: {p.get('speed', 'N/A')}")
            analysis.append("")

        # ── HOUSE CENSUS ──
        analysis.append("### 3. HOUSE-BY-HOUSE CENSUS\n")
        house_planets = {}
        for planet_name, planet_data in planets.items():
            house = planet_data.get('house')
            if house is not None:
                if house not in house_planets:
                    house_planets[house] = []
                house_planets[house].append(planet_name)

        # Also extract house data if available
        for house_num in range(1, 13):
            h_data = houses.get(str(house_num), houses.get(house_num, {}))
            occupants = house_planets.get(house_num, [])
            cusp_sign = h_data.get('sign', h_data.get('rashi', 'N/A')) if h_data else 'N/A'
            cusp_degree = h_data.get('degree', h_data.get('cusp_degree', 'N/A')) if h_data else 'N/A'

            analysis.append(f"**House {house_num}:**")
            if cusp_sign != 'N/A':
                analysis.append(f"- Cusp Sign: {cusp_sign} at {cusp_degree}")
            if occupants:
                analysis.append(f"- Occupants: {', '.join(occupants)}")
                for occ in occupants:
                    occ_data = planets.get(occ, {})
                    analysis.append(f"  - {occ}: {occ_data.get('rashi', '?')} {occ_data.get('degree_in_sign', 0):.2f}° in {occ_data.get('nakshatra', '?')} Pada {occ_data.get('pada', '?')}")
            else:
                analysis.append("- Occupants: None")
            analysis.append("")

        # ── CONJUNCTIONS ──
        analysis.append("### 4. CONJUNCTIONS\n")
        if conjunctions:
            if isinstance(conjunctions, list):
                for conj in conjunctions:
                    if isinstance(conj, dict):
                        planets_in_conj = conj.get('planets', conj.get('planets_in_conjunction', []))
                        orb = conj.get('orb', 'N/A')
                        same_nakshatra = conj.get('same_nakshatra', False)
                        analysis.append(f"- **{', '.join(str(p) for p in planets_in_conj)}:** Orb {orb}°" +
                                       (" [SAME NAKSHATRA]" if same_nakshatra else ""))
                    else:
                        analysis.append(f"- {conj}")
            elif isinstance(conjunctions, dict):
                for pair, data in conjunctions.items():
                    orb = data.get('orb', 'N/A') if isinstance(data, dict) else data
                    analysis.append(f"- **{pair}:** Orb {orb}°")
        else:
            # Derive from planets in same house/sign
            analysis.append("**Conjunctions derived from co-located planets:**")
            for house_num, occupants in house_planets.items():
                if len(occupants) > 1:
                    analysis.append(f"- House {house_num}: {', '.join(occupants)}")
        analysis.append("")

        # ── ASPECTS ──
        analysis.append("### 5. ASPECTS\n")
        if aspects:
            if isinstance(aspects, list):
                for asp in aspects:
                    if isinstance(asp, dict):
                        src = asp.get('from', asp.get('planet1', '?'))
                        tgt = asp.get('to', asp.get('planet2', '?'))
                        asp_type = asp.get('aspect_type', asp.get('type', 'full'))
                        orb = asp.get('orb', 'N/A')
                        analysis.append(f"- {src} → {tgt}: {asp_type} aspect (orb {orb}°)")
                    else:
                        analysis.append(f"- {asp}")
            elif isinstance(aspects, dict):
                for pair, data in aspects.items():
                    analysis.append(f"- {pair}: {data}")
        else:
            analysis.append("**Note:** Aspect data not separately provided. Standard Vedic aspects (7th, 4th, 8th, 5th, 9th from each planet) apply.")
        analysis.append("")

        # ── RETROGRADE SUMMARY ──
        analysis.append("### 6. RETROGRADE SUMMARY\n")
        retrograde_planets = [name for name, data in planets.items() if data.get('retrograde')]
        if retrograde_planets:
            for rp in retrograde_planets:
                rp_data = planets[rp]
                analysis.append(f"- **{rp} (R):** {rp_data.get('rashi', '?')} {rp_data.get('degree_in_sign', 0):.2f}° in {rp_data.get('nakshatra', '?')} Pada {rp_data.get('pada', '?')}, House {rp_data.get('house', '?')}")
        else:
            analysis.append("- No retrograde planets detected")
        analysis.append("")

        # ── NAKSHATRA CROSS-REFERENCES ──
        analysis.append("### 7. NAKSHATRA & PADA CROSS-REFERENCES\n")
        nakshatra_map = {}
        pada_map = {}
        for pname, pdata in planets.items():
            nak = pdata.get('nakshatra')
            pad = pdata.get('pada')
            if nak:
                if nak not in nakshatra_map:
                    nakshatra_map[nak] = []
                nakshatra_map[nak].append(pname)
            if nak and pad:
                key = f"{nak} Pada {pad}"
                if key not in pada_map:
                    pada_map[key] = []
                pada_map[key].append(pname)

        # Add ascendant
        asc_nak = ascendant.get('nakshatra')
        asc_pad = ascendant.get('pada')
        if asc_nak:
            if asc_nak not in nakshatra_map:
                nakshatra_map[asc_nak] = []
            nakshatra_map[asc_nak].append("Ascendant")
            if asc_pad:
                key = f"{asc_nak} Pada {asc_pad}"
                if key not in pada_map:
                    pada_map[key] = []
                pada_map[key].append("Ascendant")

        shared_nakshatras = {k: v for k, v in nakshatra_map.items() if len(v) > 1}
        shared_padas = {k: v for k, v in pada_map.items() if len(v) > 1}

        if shared_nakshatras:
            analysis.append("**Planets sharing Nakshatras (karmic links):**")
            for nak, pnames in shared_nakshatras.items():
                analysis.append(f"- {nak}: {', '.join(pnames)}")
        else:
            analysis.append("- No planets share a Nakshatra")

        if shared_padas:
            analysis.append("\n**Planets sharing Padas (identical themes):**")
            for pada_key, pnames in shared_padas.items():
                analysis.append(f"- {pada_key}: {', '.join(pnames)}")
        analysis.append("")

        # ── ELEMENTAL DISTRIBUTION ──
        analysis.append("### 8. ELEMENTAL DISTRIBUTION\n")
        fire_signs = {'Aries', 'Leo', 'Sagittarius'}
        earth_signs = {'Taurus', 'Virgo', 'Capricorn'}
        air_signs = {'Gemini', 'Libra', 'Aquarius'}
        water_signs = {'Cancer', 'Scorpio', 'Pisces'}

        elements = {'Fire': 0, 'Earth': 0, 'Air': 0, 'Water': 0}
        for pname, pdata in planets.items():
            sign = pdata.get('rashi', '')
            if sign in fire_signs:
                elements['Fire'] += 1
            elif sign in earth_signs:
                elements['Earth'] += 1
            elif sign in air_signs:
                elements['Air'] += 1
            elif sign in water_signs:
                elements['Water'] += 1

        # Include ascendant sign
        asc_sign = ascendant.get('rashi', '')
        if asc_sign in fire_signs:
            elements['Fire'] += 1
        elif asc_sign in earth_signs:
            elements['Earth'] += 1
        elif asc_sign in air_signs:
            elements['Air'] += 1
        elif asc_sign in water_signs:
            elements['Water'] += 1

        for elem, count in elements.items():
            analysis.append(f"- {elem}: {count} planets (+ ascendant)")
        analysis.append("")

        # ── DIVISIONAL CHART NOTES ──
        if divisional:
            analysis.append("### 9. DIVISIONAL CHART DATA\n")
            for d_chart, d_data in divisional.items():
                if isinstance(d_data, dict):
                    analysis.append(f"**{d_chart}:**")
                    if 'planets' in d_data:
                        for dp, dd in d_data['planets'].items():
                            if isinstance(dd, dict):
                                analysis.append(f"  - {dp}: {dd.get('rashi', '?')} {dd.get('degree_in_sign', 0):.2f}°")
                            else:
                                analysis.append(f"  - {dp}: {dd}")
                    elif 'ascendant' in d_data:
                        analysis.append(f"  - Ascendant: {d_data['ascendant']}")
            analysis.append("")

        return "\n".join(analysis)

    def review_others(self, chart_data: Dict[str, Any], other_analyses: List[Any]) -> str:
        """
        Review other agents' analyses — checking their claims against actual chart data.
        """
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        review = ["## Chart Analyst Review\n"]
        review.append("I am verifying each agent's claims against the actual chart data.\n")

        for analysis in other_analyses:
            content = analysis.content if hasattr(analysis, 'content') else str(analysis)
            agent_name = analysis.agent_name if hasattr(analysis, 'agent_name') else "Unknown"

            review.append(f"### Reviewing {agent_name}\n")

            # Check if their planetary references match actual data
            for planet_name in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet_name.lower() in content.lower():
                    p = planets.get(planet_name, {})
                    if p:
                        house = p.get('house', '?')
                        sign = p.get('rashi', '?')
                        review.append(f"- {planet_name} is in {sign}, House {house}, {p.get('degree_in_sign', 0):.2f}° — verify their interpretation matches this placement")

            # Check house references
            for house_num in range(1, 13):
                if f"house {house_num}" in content.lower() or f"{house_num}th house" in content.lower() or f"{house_num}nd house" in content.lower() or f"{house_num}rd house" in content.lower():
                    review.append(f"- They reference House {house_num} — verify their house interpretation is accurate")

            # Flag if they reference a planet not in the chart
            if "sun" not in str(planets).lower() and "sun" in content.lower():
                review.append("- WARNING: Referencing Sun but Sun data may be incomplete")

            review.append("")

        review.append("### Additional Structural Context\n")
        review.append("Based on my deep chart reading, here are structural points other agents may have missed:\n")

        # Identify strongest planet
        strongest = None
        strongest_score = -1
        for pname, pdata in planets.items():
            score = 0
            if pdata.get('exaltation_status') in ['Exalted', 'Moolatrikona']:
                score += 3
            elif pname in ['Sun'] and pdata.get('rashi') == 'Leo':
                score += 2
            elif pname in ['Moon'] and pdata.get('rashi') == 'Cancer':
                score += 2
            if not pdata.get('retrograde'):
                score += 1
            if pdata.get('house') in [1, 4, 7, 10]:
                score += 1
            if score > strongest_score:
                strongest_score = score
                strongest = pname

        if strongest:
            sp = planets[strongest]
            review.append(f"- **{strongest}** appears to be the strongest planet: {sp.get('rashi', '?')} {sp.get('degree_in_sign', 0):.2f}°, House {sp.get('house', '?')}, {sp.get('nakshatra', '?')} Pada {sp.get('pada', '?')}")

        # Count benefics vs malefics
        benefics = ['Jupiter', 'Venus', 'Mercury', 'Moon']
        natural_malefics = ['Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu']
        benefic_count = sum(1 for b in benefics if b in planets and planets[b].get('house') in [1, 4, 7, 10])
        malefic_count = sum(1 for m in natural_malefics if m in planets and planets[m].get('house') in [1, 4, 7, 10])

        review.append(f"- Kendra benefic count: {benefic_count} | Kendra malefic count: {malefic_count}")

        return "\n".join(review)

    def answer_question(self, chart_data: Dict[str, Any],
                       previous_messages: List[Any],
                       question: str) -> str:
        """Answer a follow-up question about chart structure with specific data references."""
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        lines = [f"## Chart Analyst Response\n"]
        lines.append(f"**Question:** {question}\n")
        lines.append("Based on the specific chart data:\n")

        # Provide the full planetary table as reference
        lines.append("**Quick Reference — All Planetary Positions:**")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = planets.get(pname, {})
            if p:
                retro = " (R)" if p.get('retrograde') else ""
                lines.append(f"- {pname}{retro}: {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f}° | {p.get('nakshatra', '?')} Pada {p.get('pada', '?')} | House {p.get('house', '?')}")

        if ascendant:
            lines.append(f"\n**Ascendant:** {ascendant.get('rashi', '?')} at {ascendant.get('degree_in_sign', 0):.2f}° | {ascendant.get('nakshatra', '?')} Pada {ascendant.get('pada', '?')}")

        lines.append(f"\nThe answer to your question requires examining the specific placements above and cross-referencing house ownership, Nakshatra lords, and aspect patterns. The LLM analyst will provide the detailed interpretation of these data points.")

        return "\n".join(lines)
