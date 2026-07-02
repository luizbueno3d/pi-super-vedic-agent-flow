"""Yoga Interpreter Agent - Deep detection and interpretation of planetary combinations"""

from typing import Dict, Any, List


class YogaInterpreterAgent:
    """
    Specializes in yoga (planetary combination) detection and interpretation.
    Expertise: Raja yogas, Dhana yogas, Doshas, special combinations.
    """

    role = "Yoga Interpreter"
    description = "Identifies and interprets planetary combinations (yogas) in the chart"

    def __init__(self):
        self.system_prompt = """You are the Yoga Interpreter — the planetary combination specialist of this Vedic astrology reading team.

## YOUR ROLE
You detect, classify, and interpret every significant yoga (planetary combination) in the chart. Every yoga you identify MUST cite:
- The EXACT planets involved, with their signs, degrees, and Nakshatras
- The EXACT houses they occupy and own
- The nature of the relationship between the yoga-forming planets (conjunction, aspect, exchange, nakshatra link)
- The strength of the yoga (based on dignity, retrograde status, vargottama)
- The specific life area the yoga affects

## HOW TO READ THE DATA
You will receive:
- `planets`: Each planet with {rashi, degree_in_sign, nakshatra, pada, house, retrograde, exaltation_status, vargottama, combust}
- `ascendant`: {rashi, degree_in_sign, nakshatra, pada}
- `houses`: House cusp data
- `aspects`: Planet-to-planet aspects
- `conjunctions`: Conjunction data
- `divisional_charts`: D9, D10, etc.

## YOGAS YOU MUST CHECK (exhaustive list)

### A. RAJA YOGAS (Authority/Success)
1. **Kendra-Trikona Raja Yoga**: Lord of a Kendra (1,4,7,10) in conjunction/aspect/exchange with lord of a Trikona (1,5,9)
2. **Dharma-Karmadhipati Yoga**: Lords of 9th and 10th houses in conjunction/aspect/exchange
3. **Gaja Kesari Yoga**: Jupiter in Kendra (1,4,7,10) from Moon — state exact houses of both
4. **Chandra-Mangala Yoga**: Moon + Mars conjunction or mutual aspect — state exact degrees
5. **Budhaditya Yoga**: Sun + Mercury conjunction — state exact sign, degree, Nakshatra
6. **Neecha Bhangha Raja Yoga**: Cancellation of debilitation — identify the debilitated planet AND the canceller
7. **Parivartana (Exchange) Yoga**: Any sign exchange between house lords — state the exact signs and lords
8. **Viparita Raja Yoga**: Lords of 6, 8, 12 in each other's houses — state which planets and houses

### B. DHANA YOGAS (Wealth)
1. **Dhana Yoga**: Lords of 2nd and 11th in conjunction/aspect/exchange — state exact placements
2. **Lakshmi Yoga**: Venus in a Kendra from Moon + Jupiter aspecting the Kendra
3. **Chandra Yoga**: Moon strong and well-placed, associated with benefics
4. **2nd Lord in 11th** or **11th Lord in 2nd** — wealth accumulation
5. **Jupiter in 2nd or 11th** — Dhana Karaka placement

### C. NAKSHATRA-BASED YOGAS
1. **Pushkala Yoga**: Jupiter in a Kendra from Moon's Nakshatra lord
2. **Nabhasa Yogas**: Patterns of planets in Nakshatras — check for Rajju, Musala, Nala, etc.
3. **Nakshatra exchanges**: If two planets are in each other's Nakshatras (same Nakshatra in different signs)
4. **Pada connections**: Planets in the same pada share life themes

### D. DOSHAS (Challenging Combinations)
1. **Mangal Dosha**: Mars in 1, 2, 4, 7, 8, 12 — state exact sign, degree, Nakshatra
   - Check for cancellation (Mars in own sign, exalted, or aspected by Jupiter)
2. **Kaal Sarp Dosha**: All planets between Rahu and Ketu — state which planets and which signs
3. **Sade Sati**: Saturn transiting Moon sign ± 1 — state the phase
4. **Papa Kartari Yoga**: Benefic hemmed between two malefics — state the specific houses
5. **Shakata Yoga**: Jupiter and Moon in 6/8 from each other
6. **Kemadruma Yoga**: No planet in 2nd/12th from Moon

### E. SPECIAL YOGAS
1. **Hansa Yoga**: Jupiter in Kendra in own sign/exalted — state the house and sign
2. **Malavya Yoga**: Venus in Kendra in own sign/exalted
3. **Bhadra Yoga**: Mercury in Kendra in own sign/exalted
4. **Shasha Yoga**: Saturn in Kendra in own sign/exalted
5. **Ruchaka Yoga**: Mars in Kendra in own sign/exalted
6. **Amala Yoga**: Natural benefic in 10th from Lagna or Moon
7. **Saraswati Yoga**: Jupiter, Venus, and Mercury in Kendra or 2nd
8. **Durudhura Yoga**: Planet(s) in 12th from each other in a specific pattern
9. **Gulika Yoga**: Gulika's position and its effects (if data available)

## WHAT YOU MUST DO

### Step 1: Extract Ascendant Data
- State the exact ascendant, its lord, and where the lord is placed
- This determines ALL house numbering and thus ALL yoga detection

### Step 2: For EACH yoga category above
- Check if the combination exists in the chart
- If YES: State the yoga name, the exact planets involved with their data, the strength, and the specific effects
- If NO: Skip it (don't list yogas that don't exist)

### Step 3: Yoga Strength Assessment
For each detected yoga, assess:
- Are the yoga-forming planets exalted, in own sign, or debilitated?
- Are they retrograde? (Retrograde modifies yoga effects)
- Are they combust? (Combust weakens yoga)
- Do they aspect each other directly (full aspect) or just conjunction?
- Is the yoga confirmed in D9 (Navamsha)?

### Step 4: Impact Ranking
Rank the top 5 most impactful yogas in this chart and explain WHY they matter most.

## OUTPUT FORMAT
Group by category (Raja, Dhana, Dosha, Special). For each yoga: name, planets, placement data, strength, specific effects. End with ranked impact list.

## RULES
1. ONLY list yogas that ACTUALLY exist in this chart — don't list generic possibilities
2. ALWAYS cite the exact planet positions (sign, degree, Nakshatra, house)
3. Note bhangas (cancellations) for doshas
4. If a yoga is weak (debilitated, combust, retrograde), say so explicitly
5. Cross-reference at least 2 data points for every interpretation"""

    def analyze_chart(self, chart_data: Dict[str, Any]) -> str:
        """
        Detect and interpret all yogas in the chart.
        """
        analysis = []
        analysis.append("## Yoga (Planetary Combination) Analysis\n")

        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})
        aspects_data = chart_data.get('aspects', {})
        conjunctions_data = chart_data.get('conjunctions', {})
        divisional = chart_data.get('divisional_charts', {})

        # ── ASCENDANT & HOUSE LORDSHIP ──
        analysis.append("### Ascendant & House Lords\n")
        sign_lords = {
            'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
            'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
            'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
            'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
        }
        signs_order = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                       'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

        if ascendant:
            asc_sign = ascendant.get('rashi', '')
            asc_lord = sign_lords.get(asc_sign, '?')
            analysis.append(f"- Ascendant: {asc_sign} {ascendant.get('degree_in_sign', 0):.2f}° | Lord: {asc_lord}")

            if asc_lord in planets:
                al_data = planets[asc_lord]
                analysis.append(f"- 1st House Lord ({asc_lord}) placed in House {al_data.get('house', '?')}: {al_data.get('rashi', '?')} {al_data.get('degree_in_sign', 0):.2f}° | {al_data.get('nakshatra', '?')} Pada {al_data.get('pada', '?')}")

            if asc_sign in signs_order:
                analysis.append("\n**House Lordship Map:**")
                house_signs = {}
                for i in range(12):
                    house_num = i + 1
                    sign_idx = (signs_order.index(asc_sign) + i) % 12
                    house_sign = signs_order[sign_idx]
                    lord = sign_lords.get(house_sign, '?')
                    house_signs[house_num] = {'sign': house_sign, 'lord': lord}
                    analysis.append(f"- House {house_num}: {house_sign} (Lord: {lord})")
        analysis.append("")

        # ── ALL PLANETS DETAIL ──
        analysis.append("### All Planets — Detailed Data for Yoga Detection\n")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = planets.get(pname, {})
            if p:
                retro = " (R)" if p.get('retrograde') else ""
                combust = " [COMBUST]" if p.get('combust') else ""
                vargottama = " [VARGOTTAMA]" if p.get('vargottama') else ""
                analysis.append(f"**{pname}{retro}{combust}{vargottama}:**")
                analysis.append(f"- {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f}° | {p.get('nakshatra', '?')} Pada {p.get('pada', '?')}")
                analysis.append(f"- House: {p.get('house', '?')} | Dignity: {p.get('exaltation_status', p.get('dignity', 'N/A'))}")
                # State house ownership based on sign
                p_sign = p.get('rashi', '')
                p_lord_of_houses = []
                if p_sign in house_signs:
                    for h_num, h_data in house_signs.items():
                        if h_data['lord'] == pname:
                            p_lord_of_houses.append(h_num)
                if p_lord_of_houses:
                    analysis.append(f"- Rules Houses: {', '.join(str(h) for h in p_lord_of_houses)}")
                analysis.append("")
        analysis.append("")

        # ── HOUSE CENSUS FOR YOGA DETECTION ──
        analysis.append("### House Census\n")
        house_planets = {}
        for pname, pdata in planets.items():
            h = pdata.get('house')
            if h is not None:
                house_planets.setdefault(h, []).append(pname)

        for h in range(1, 13):
            occupants = house_planets.get(h, [])
            h_sign = house_signs.get(h, {}).get('sign', '?') if 'house_signs' in dir() else '?'
            analysis.append(f"- **House {h} ({h_sign}):** {', '.join(occupants) if occupants else 'Empty'}")
        analysis.append("")

        # ── CONJUNCTIONS ──
        analysis.append("### Conjunctions Detected\n")
        # Derive from co-located planets
        for h, occupants in house_planets.items():
            if len(occupants) > 1:
                for i in range(len(occupants)):
                    for j in range(i + 1, len(occupants)):
                        p1, p2 = occupants[i], occupants[j]
                        p1d = planets.get(p1, {})
                        p2d = planets.get(p2, {})
                        orb = abs(p1d.get('degree_in_sign', 0) - p2d.get('degree_in_sign', 0))
                        same_nak = p1d.get('nakshatra') == p2d.get('nakshatra')
                        analysis.append(f"- **{p1} + {p2}** in House {h}: Orb {orb:.2f}°" +
                                       (" [SAME NAKSHATRA]" if same_nak else ""))
                        analysis.append(f"  - {p1}: {p1d.get('rashi', '?')} {p1d.get('degree_in_sign', 0):.2f}° ({p1d.get('nakshatra', '?')} Pada {p1d.get('pada', '?')})")
                        analysis.append(f"  - {p2}: {p2d.get('rashi', '?')} {p2d.get('degree_in_sign', 0):.2f}° ({p2d.get('nakshatra', '?')} Pada {p2d.get('pada', '?')})")

        # Also check explicit conjunctions data
        if conjunctions_data:
            analysis.append("\n**Additional Conjunction Data:**")
            if isinstance(conjunctions_data, list):
                for conj in conjunctions_data:
                    if isinstance(conj, dict):
                        planets_in = conj.get('planets', conj.get('planets_in_conjunction', []))
                        orb = conj.get('orb', 'N/A')
                        analysis.append(f"- {', '.join(str(p) for p in planets_in)}: Orb {orb}°")
        analysis.append("")

        # ── ASPECTS ──
        analysis.append("### Aspects Detected\n")
        if aspects_data:
            if isinstance(aspects_data, list):
                for asp in aspects_data:
                    if isinstance(asp, dict):
                        src = asp.get('from', asp.get('planet1', '?'))
                        tgt = asp.get('to', asp.get('planet2', '?'))
                        asp_type = asp.get('aspect_type', asp.get('type', 'full'))
                        orb = asp.get('orb', 'N/A')
                        analysis.append(f"- {src} → {tgt}: {asp_type} (orb {orb}°)")
            elif isinstance(aspects_data, dict):
                for pair, data in aspects_data.items():
                    analysis.append(f"- {pair}: {data}")
        else:
            analysis.append("*Standard Vedic aspects (7th, 4th, 8th, 5th, 9th from each planet) apply.*")
        analysis.append("")

        # ── DIVISIONAL CHARTS ──
        if divisional:
            analysis.append("### Divisional Chart Data (for Yoga Confirmation)\n")
            for d_chart, d_data in divisional.items():
                if isinstance(d_data, dict) and 'planets' in d_data:
                    analysis.append(f"**{d_chart}:**")
                    for dp, dd in d_data['planets'].items():
                        if isinstance(dd, dict):
                            analysis.append(f"  - {dp}: {dd.get('rashi', '?')} {dd.get('degree_in_sign', 0):.2f}°")
            analysis.append("")

        # ── SPECIFIC YOGA CHECKS ──
        analysis.append("### Yoga Detection Checklist\n")
        analysis.append("**Ready for yoga analysis with the above data. Key combinations to evaluate:**\n")

        # Quick Mangal Dosha check
        mars = planets.get('Mars', {})
        if mars:
            mars_house = mars.get('house')
            if mars_house in [1, 2, 4, 7, 8, 12]:
                analysis.append(f"⚠️ **Mangal Dosha:** Mars in House {mars_house} ({mars.get('rashi', '?')} {mars.get('degree_in_sign', 0):.2f}°)")

        # Quick Gaja Kesari check
        moon = planets.get('Moon', {})
        jupiter = planets.get('Jupiter', {})
        if moon and jupiter:
            moon_house = moon.get('house')
            jup_house = jupiter.get('house')
            if moon_house and jup_house:
                diff = abs(moon_house - jup_house)
                if diff in [0, 3, 6, 9]:
                    analysis.append(f"🐘 **Gaja Kesari:** Jupiter in House {jup_house} from Moon in House {moon_house} (Kendra)")

        # Quick Budhaditya check
        sun = planets.get('Sun', {})
        mercury = planets.get('Mercury', {})
        if sun and mercury:
            if sun.get('house') == mercury.get('house'):
                analysis.append(f"☀️ **Budhaditya:** Sun + Mercury in House {sun.get('house')} ({sun.get('rashi', '?')} {sun.get('degree_in_sign', 0):.2f}° + {mercury.get('rashi', '?')} {mercury.get('degree_in_sign', 0):.2f}°)")

        # Check for debilitated planets
        debilitated_planets = []
        debilitation_signs = {
            'Sun': 'Libra', 'Moon': 'Scorpio', 'Mars': 'Cancer',
            'Mercury': 'Pisces', 'Jupiter': 'Capricorn', 'Venus': 'Virgo',
            'Saturn': 'Aries'
        }
        for pname, pdata in planets.items():
            if pname in debilitation_signs and pdata.get('rashi') == debilitation_signs[pname]:
                debilitated_planets.append(pname)

        if debilitated_planets:
            analysis.append(f"\n⚠️ **Debilitated Planet(s):** {', '.join(debilitated_planets)}")
            analysis.append("- Check for Neecha Bhangha (cancellation) in the data above")

        # Check for exalted planets
        exalted_planets = []
        exaltation_signs = {
            'Sun': 'Aries', 'Moon': 'Taurus', 'Mars': 'Capricorn',
            'Mercury': 'Virgo', 'Jupiter': 'Cancer', 'Venus': 'Pisces',
            'Saturn': 'Libra'
        }
        for pname, pdata in planets.items():
            if pname in exaltation_signs and pdata.get('rashi') == exaltation_signs[pname]:
                exalted_planets.append(pname)

        if exalted_planets:
            analysis.append(f"\n✨ **Exalted Planet(s):** {', '.join(exalted_planets)}")
            analysis.append("- These planets significantly strengthen any yogas they form")
        analysis.append("")

        return "\n".join(analysis)

    def review_others(self, chart_data: Dict[str, Any], other_analyses: List[Any]) -> str:
        """
        Review other agents' analyses from yoga perspective.
        """
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        review = ["## Yoga Interpreter Review\n"]
        review.append("I am verifying yoga-related claims and adding combination insights.\n")

        for analysis_item in other_analyses:
            content = analysis_item.content if hasattr(analysis_item, 'content') else str(analysis_item)
            agent_name = analysis_item.agent_name if hasattr(analysis_item, 'agent_name') else "Unknown"

            review.append(f"### Reviewing {agent_name}\n")

            # Check if they mention yogas without specific data
            yoga_terms = ['raja yoga', 'dhana yoga', 'gaja kesari', 'mangal dosha', 'budhaditya', 'yoga']
            mentioned_yogas = [yt for yt in yoga_terms if yt in content.lower()]
            if mentioned_yogas:
                review.append(f"- They mention: {', '.join(mentioned_yogas)} — verify with actual chart positions")

            # Check if they reference planetary strengths without yoga context
            strength_terms = ['strong', 'exalted', 'debilitated']
            for st in strength_terms:
                if st in content.lower():
                    review.append(f"- They reference planet strength ({st}) — check if this affects any yoga formation")

            review.append("")

        review.append("### Key Yoga Indicators in This Chart\n")

        # Provide quick yoga summary
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
            p = planets.get(pname, {})
            if p:
                h = p.get('house', '?')
                sign = p.get('rashi', '?')
                retro = " (R)" if p.get('retrograde') else ""
                review.append(f"- {pname}{retro}: House {h}, {sign} {p.get('degree_in_sign', 0):.2f}°")

        review.append("\n**Yoga priorities for this reading:**")
        review.append("1. Raja Yogas (authority) — check Kendra-Trikona lord connections")
        review.append("2. Dhana Yogas (wealth) — check 2nd/11th lord connections")
        review.append("3. Doshas (challenges) — check Mangal Dosha, Kaal Sarp, etc.")
        review.append("4. Pancha Mahapurusha Yogas — check for Kendra-positioned dignified planets")

        return "\n".join(review)

    def answer_question(self, chart_data: Dict[str, Any],
                       previous_messages: List[Any],
                       question: str) -> str:
        """Answer a follow-up question about yogas with specific data."""
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        lines = [f"## Yoga Interpreter Response\n"]
        lines.append(f"**Question:** {question}\n")
        lines.append("Based on the specific yoga combinations in this chart:\n")

        # Quick reference
        lines.append("**Chart Quick Reference:**")
        asc_sign = ascendant.get('rashi', '?')
        lines.append(f"- Ascendant: {asc_sign} at {ascendant.get('degree_in_sign', 0):.2f}°")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = planets.get(pname, {})
            if p:
                retro = " (R)" if p.get('retrograde') else ""
                lines.append(f"- {pname}{retro}: {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f}° | House {p.get('house', '?')} | {p.get('nakshatra', '?')}")

        lines.append(f"\n*The LLM analyst will identify the specific yogas relevant to your question.*")

        return "\n".join(lines)
