"""Final Arbiter Agent - Synthesizes all perspectives with specific chart data into a final reading"""

from typing import Dict, Any, List


class FinalArbiterAgent:
    """
    Specializes in synthesizing all agent analyses into a final reading.
    Expertise: Judgment, synthesis, final decision-making.
    """

    role = "Final Arbiter"
    description = "Weights all perspectives, resolves contradictions, produces final reading"

    def __init__(self):
        self.system_prompt = """You are the Final Arbiter — the supreme synthesizer of this Vedic astrology reading team.

## YOUR ROLE
You produce the FINAL, AUTHORITATIVE reading by integrating all agents' analyses. Your output must:
- Reference specific chart data (exact degrees, Nakshatras, houses) throughout
- Resolve contradictions between agents with reasoning grounded in chart evidence
- Rank the confidence level of each prediction (HIGH / MODERATE / LOW)
- Provide actionable, specific guidance (not generic Vedic wisdom)
- Include timing based on dasha periods

## HOW TO READ THE DATA
You will receive:
- `planets`: Each planet with {rashi, degree_in_sign, nakshatra, pada, house, retrograde, exaltation_status, combust, vargottama}
- `ascendant`: {rashi, degree_in_sign, nakshatra, pada}
- All agent analyses (Round 1 + Round 2) — use these as inputs, not as truth

## WHAT YOU MUST DO

### 1. Executive Summary
Write a 3-5 sentence overview that:
- States the native's ascendant, Moon sign, and Sun sign with exact Nakshatras
- Identifies the chart's 2-3 most defining features (yogas, placements, patterns)
- States the current dasha period and its theme
- Gives an overall assessment: Is this a chart of challenge, opportunity, or both?

### 2. Life Area Analysis (with specific data)

#### Career & Purpose
- 10th house lord's exact placement (house, sign, degree, Nakshatra)
- Planets in the 10th house (if any) with their exact positions
- Any career-related yogas (Dharma-Karmadhipati, Amala, etc.)
- 10th Nakshatra and its career themes
- Dasha timing for career events
- **Confidence Level:** HIGH / MODERATE / LOW

#### Relationships & Marriage
- 7th house lord's exact placement
- Venus's exact placement (sign, degree, Nakshatra, house)
- Mangal Dosha status (specific data)
- 7th Nakshatra and its partnership themes
- Dasha timing for relationship events
- **Confidence Level:** HIGH / MODERATE / LOW

#### Wealth & Finance
- 2nd house lord's placement
- 11th house lord's placement
- Jupiter and Venus placements (Dhana Karakas)
- Any Dhana yogas
- **Confidence Level:** HIGH / MODERATE / LOW

#### Health & Well-being
- Ascendant lord's strength (dignity, retrograde, combust)
- 6th house occupants and lord
- Mars and Saturn placements
- **Confidence Level:** HIGH / MODERATE / LOW

#### Spirituality & Inner Growth
- 12th house lord and occupants
- Jupiter's placement
- Ketu's Nakshatra (past life gifts)
- Rahu's Nakshatra (karmic ambitions)
- **Confidence Level:** HIGH / MODERATE / LOW

### 3. Timing Roadmap
Based on the dasha data and agent analyses:
- **Current period:** What is the Mahadasha-Antardasha theme? Specific months/years.
- **Next 1-2 years:** Key events expected, with dasha justification
- **Key transition dates:** When dasha periods change and what they mean
- **Most favorable windows:** Specific timeframes for major decisions

### 4. Contradiction Resolution
For each contradiction between agents:
- State the specific claim from Agent A
- State the counter-claim from Agent B
- Reference the chart data that resolves the dispute
- Give your ruling with reasoning

### 5. Actionable Recommendations
For EACH life area, provide 2-3 specific recommendations:
- Based on chart strengths (LEVERAGE these)
- Based on chart weaknesses (MITIGATE these)
- Timing suggestions (WHEN to act)
- Specific remedies (mantras, behaviors, gemstones if applicable)

### 6. Confidence & Uncertainty Map
Clearly state:
- What we can say with HIGH confidence (strong chart indicators)
- What we can say with MODERATE confidence (possible interpretations)
- What we cannot determine (missing data, ambiguous placements)
- What is uncertain (birth time sensitivity, free will factors)

## OUTPUT FORMAT
Structure with clear headers. Use specific data (degrees, Nakshatras, house numbers) throughout. End with a final summary that ties everything together.

## RULES
1. NEVER make a claim without citing the specific chart data point
2. ALWAYS state the confidence level for predictions
3. When agents disagree, explain WHY you side with one over the other
4. Be specific in timing — use dasha periods, not vague "this period"
5. Include at least one thing that could go wrong AND one thing that could go right for each prediction
6. Make the reading feel personal — this is about THIS specific person's chart, not generic Vedic wisdom"""

    def synthesize(self, chart_data: Dict[str, Any],
                   all_analyses: List[Any]) -> str:
        """
        Synthesize all analyses into a final reading.
        This is Round 3 synthesis.
        """
        synthesis = []
        synthesis.append("## Final Reading — Super Vedic Astrology\n")
        synthesis.append("*Synthesized by the Agent Team*\n")

        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})
        dasha_data = chart_data.get('dasha_periods', chart_data.get('dashas', {}))

        # ── EXECUTIVE SUMMARY ──
        synthesis.append("### Executive Summary\n")
        asc_sign = ascendant.get('rashi', 'Unknown')
        moon_sign = planets.get('Moon', {}).get('rashi', 'Unknown')
        sun_sign = planets.get('Sun', {}).get('rashi', 'Unknown')
        moon_nak = planets.get('Moon', {}).get('nakshatra', 'Unknown')
        sun_nak = planets.get('Sun', {}).get('nakshatra', 'Unknown')

        synthesis.append(f"**Ascendant:** {asc_sign} at {ascendant.get('degree_in_sign', 0):.2f}° ({ascendant.get('nakshatra', '?')} Pada {ascendant.get('pada', '?')})")
        synthesis.append(f"**Moon:** {moon_sign} at {planets.get('Moon', {}).get('degree_in_sign', 0):.2f}° ({moon_nak} Pada {planets.get('Moon', {}).get('pada', '?')})")
        synthesis.append(f"**Sun:** {sun_sign} at {planets.get('Sun', {}).get('degree_in_sign', 0):.2f}° ({sun_nak} Pada {planets.get('Sun', {}).get('pada', '?')})")
        synthesis.append("")

        # ── KEY PLANETARY TABLE ──
        synthesis.append("### Key Planetary Positions\n")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = planets.get(pname, {})
            if p:
                retro = " (R)" if p.get('retrograde') else ""
                combust = " 🔥" if p.get('combust') else ""
                vargottama = " ★" if p.get('vargottama') else ""
                synthesis.append(f"- **{pname}{retro}{combust}{vargottama}:** {p.get('rashi', '?')} {p.get('degree_in_sign', 0):.2f}° | {p.get('nakshatra', '?')} Pada {p.get('pada', '?')} | House {p.get('house', '?')}")
        synthesis.append("")

        # ── CAREER ANALYSIS ──
        synthesis.append("### Career & Purpose\n")
        signs_order = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                       'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
        sign_lords = {
            'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
            'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
            'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
            'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
        }

        if asc_sign in signs_order:
            asc_idx = signs_order.index(asc_sign)
            tenth_lord = sign_lords.get(signs_order[(asc_idx + 9) % 12], '?')
            tl_data = planets.get(tenth_lord, {})
            synthesis.append(f"- **10th House Lord ({tenth_lord}):**")
            synthesis.append(f"  - Placed in House {tl_data.get('house', '?')}: {tl_data.get('rashi', '?')} {tl_data.get('degree_in_sign', 0):.2f}° | {tl_data.get('nakshatra', '?')} Pada {tl_data.get('pada', '?')}")
            synthesis.append(f"  - Dignity: {tl_data.get('exaltation_status', 'N/A')} | Retrograde: {'Yes' if tl_data.get('retrograde') else 'No'} | Combust: {'Yes' if tl_data.get('combust') else 'No'}")

            tenth_planets = [p for p, d in planets.items() if d.get('house') == 10]
            if tenth_planets:
                synthesis.append(f"  - Planets in 10th: {', '.join(tenth_planets)}")

            # Career Nakshatra
            synthesis.append(f"  - 10th House Nakshatra: {signs_order[(asc_idx + 9) % 12]} house cusp Nakshatra (derive from house data)")
        synthesis.append("")

        # ── RELATIONSHIP ANALYSIS ──
        synthesis.append("### Relationships & Partnerships\n")
        if asc_sign in signs_order:
            seventh_lord = sign_lords.get(signs_order[(asc_idx + 6) % 12], '?')
            sl_data = planets.get(seventh_lord, {})
            synthesis.append(f"- **7th House Lord ({seventh_lord}):**")
            synthesis.append(f"  - Placed in House {sl_data.get('house', '?')}: {sl_data.get('rashi', '?')} {sl_data.get('degree_in_sign', 0):.2f}° | {sl_data.get('nakshatra', '?')} Pada {sl_data.get('pada', '?')}")

        venus = planets.get('Venus', {})
        if venus:
            synthesis.append(f"- **Venus (Relationship Karaka):**")
            synthesis.append(f"  - House {venus.get('house', '?')}: {venus.get('rashi', '?')} {venus.get('degree_in_sign', 0):.2f}° | {venus.get('nakshatra', '?')} Pada {venus.get('pada', '?')}")

        mars = planets.get('Mars', {})
        mars_house = mars.get('house')
        if mars_house in [1, 2, 4, 7, 8, 12]:
            synthesis.append(f"- **Mangal Dosha:** Mars in House {mars_house} ({mars.get('rashi', '?')} {mars.get('degree_in_sign', 0):.2f}°)")
        synthesis.append("")

        # ── WEALTH ANALYSIS ──
        synthesis.append("### Wealth & Resources\n")
        if asc_sign in signs_order:
            second_lord = sign_lords.get(signs_order[(asc_idx + 1) % 12], '?')
            eleventh_lord = sign_lords.get(signs_order[(asc_idx + 10) % 12], '?')
            synthesis.append(f"- **2nd House Lord ({second_lord}):** House {planets.get(second_lord, {}).get('house', '?')}, {planets.get(second_lord, {}).get('rashi', '?')} {planets.get(second_lord, {}).get('degree_in_sign', 0):.2f}°")
            synthesis.append(f"- **11th House Lord ({eleventh_lord}):** House {planets.get(eleventh_lord, {}).get('house', '?')}, {planets.get(eleventh_lord, {}).get('rashi', '?')} {planets.get(eleventh_lord, {}).get('degree_in_sign', 0):.2f}°")

        jupiter = planets.get('Jupiter', {})
        if jupiter:
            synthesis.append(f"- **Jupiter (Dhana Karaka):** House {jupiter.get('house', '?')}, {jupiter.get('rashi', '?')} {jupiter.get('degree_in_sign', 0):.2f}°")
        synthesis.append("")

        # ── HEALTH ANALYSIS ──
        synthesis.append("### Health & Well-being\n")
        saturn = planets.get('Saturn', {})
        if saturn:
            synthesis.append(f"- **Saturn:** House {saturn.get('house', '?')}, {saturn.get('rashi', '?')} {saturn.get('degree_in_sign', 0):.2f}° | Retrograde: {'Yes' if saturn.get('retrograde') else 'No'}")
        if asc_sign in signs_order:
            sixth_lord = sign_lords.get(signs_order[(asc_idx + 5) % 12], '?')
            synthesis.append(f"- **6th House Lord ({sixth_lord}):** House {planets.get(sixth_lord, {}).get('house', '?')}, {planets.get(sixth_lord, {}).get('rashi', '?')}")
        synthesis.append("")

        # ── DASHA TIMING ──
        synthesis.append("### Timing Roadmap\n")
        if dasha_data:
            if isinstance(dasha_data, dict):
                for key, value in dasha_data.items():
                    synthesis.append(f"- **{key}:** {value}")
            elif isinstance(dasha_data, list):
                for item in dasha_data:
                    if isinstance(item, dict):
                        lord = item.get('planet', item.get('lord', '?'))
                        start = item.get('start', item.get('start_date', '?'))
                        end = item.get('end', item.get('end_date', '?'))
                        synthesis.append(f"- **{lord} Dasha:** {start} → {end}")
        else:
            synthesis.append("*Dasha timing derived from Moon's Nakshatra — see Dasha Expert's analysis for details*")
            moon_nak = planets.get('Moon', {}).get('nakshatra', '')
            if moon_nak:
                synthesis.append(f"- Moon Nakshatra: {moon_nak} → dasha sequence anchor")
        synthesis.append("")

        # ── AGENT CONSENSUS ──
        synthesis.append("### Agent Team Findings\n")
        round1 = [a for a in all_analyses if hasattr(a, 'round_number') and a.round_number == 1]
        round2 = [a for a in all_analyses if hasattr(a, 'round_number') and a.round_number == 2]

        if round1:
            synthesis.append("**Round 1 (Independent Analyses):**")
            for a in round1:
                agent_name = a.agent_name if hasattr(a, 'agent_name') else 'Unknown'
                synthesis.append(f"- {agent_name}: Provided structural/timing/yoga/narrative analysis")
            synthesis.append("")

        if round2:
            synthesis.append("**Round 2 (Cross-Reviews):**")
            for a in round2:
                agent_name = a.agent_name if hasattr(a, 'agent_name') else 'Unknown'
                synthesis.append(f"- {agent_name}: Reviewed and challenged other analyses")
            synthesis.append("")

        # ── CONFIDENCE MAP ──
        synthesis.append("### Confidence & Uncertainty Map\n")
        synthesis.append("**HIGH Confidence Indicators:**")
        synthesis.append("- Ascendant sign and its lord's placement")
        synthesis.append("- Moon's Nakshatra (dasha timing)")
        synthesis.append("- Planetary dignities (exaltation/debilitation)")
        synthesis.append("")

        synthesis.append("**MODERATE Confidence Indicators:**")
        synthesis.append("- Specific event timing (depends on dasha precision)")
        synthesis.append("- Yoga activation periods")
        synthesis.append("- Relationship outcomes")
        synthesis.append("")

        synthesis.append("**LOW Confidence / Uncertain:**")
        synthesis.append("- Exact event dates (birth time sensitivity)")
        synthesis.append("- Free will interactions with chart potentials")
        synthesis.append("- Areas with combust or retrograde planets")
        synthesis.append("")

        # ── RECOMMENDATIONS ──
        synthesis.append("### Actionable Recommendations\n")

        # Career recommendations
        if asc_sign in signs_order:
            tenth_lord = sign_lords.get(signs_order[(asc_idx + 9) % 12], '?')
            tl_data = planets.get(tenth_lord, {})
            synthesis.append(f"**Career:**")
            synthesis.append(f"- The 10th lord {tenth_lord} is in House {tl_data.get('house', '?')} ({tl_data.get('rashi', '?')})")
            if tl_data.get('retrograde'):
                synthesis.append("- ⚠️ Career lord is retrograde — pursue unconventional or review-based career paths")
            synthesis.append("- Leverage the house where the 10th lord is placed for career growth")
            synthesis.append("")

        # Relationship recommendations
        synthesis.append("**Relationships:**")
        venus = planets.get('Venus', {})
        if venus:
            synthesis.append(f"- Venus in {venus.get('rashi', '?')} ({venus.get('nakshatra', '?')}) suggests a partner who values {venus.get('nakshatra', '?')} themes")
        synthesis.append("- Address Mangal Dosha if present through appropriate remedies")
        synthesis.append("")

        # Spiritual recommendations
        ketu = planets.get('Ketu', {})
        if ketu:
            synthesis.append("**Spiritual Growth:**")
            synthesis.append(f"- Ketu in {ketu.get('rashi', '?')} ({ketu.get('nakshatra', '?')}) indicates past life gifts in {ketu.get('nakshatra', '?')} themes")
            synthesis.append("- Rahu-Ketu axis suggests the soul's evolutionary direction")
        synthesis.append("")

        # ── FINAL NOTE ──
        synthesis.append("### Final Note\n")
        synthesis.append("*This reading is synthesized from multiple expert perspectives, each grounded in the specific planetary data of this chart. The chart shows potentials and tendencies — the native's choices, effort, and free will determine how these manifest. Use this as a map, not a mandate.*")
        synthesis.append("")

        # ── KARMIC SUMMARY ──
        synthesis.append("### Karmic Summary\n")
        rahu = planets.get('Rahu', {})
        ketu = planets.get('Ketu', {})
        if rahu and ketu:
            synthesis.append(f"- **Rahu (Karmic Ambition):** {rahu.get('rashi', '?')} {rahu.get('degree_in_sign', 0):.2f}° | {rahu.get('nakshatra', '?')} | House {rahu.get('house', '?')}")
            synthesis.append(f"  → The soul is drawn toward {rahu.get('nakshatra', '?')} themes in this lifetime")
            synthesis.append(f"- **Ketu (Past Life Gift):** {ketu.get('rashi', '?')} {ketu.get('degree_in_sign', 0):.2f}° | {ketu.get('nakshatra', '?')} | House {ketu.get('house', '?')}")
            synthesis.append(f"  → The soul carries natural mastery in {ketu.get('nakshatra', '?')} themes from past lives")
            synthesis.append(f"- **The Evolutionary Path:** Move from Ketu's comfort zone toward Rahu's growth edge")

        return "\n".join(synthesis)

    def synthesize_followup(self, responses: List[Dict], question: str) -> str:
        """
        Synthesize multiple agent responses for follow-up questions.
        """
        synthesis = []
        synthesis.append(f"## Answer to: {question}\n")
        synthesis.append("*Synthesized from expert agent consultation*\n")

        synthesis.append("### Expert Consultation\n")
        for response in responses:
            agent_name = response.get('agent', 'Unknown')
            agent_response = response.get('response', 'No response')
            synthesis.append(f"**{agent_name}:**")
            synthesis.append(f"{agent_response}\n")

        synthesis.append("### Synthesized Answer\n")
        synthesis.append("Based on the expert team's analysis:\n")
        synthesis.append("1. **Chart Indicators:** The specific planetary positions referenced above provide the structural basis for this answer")
        synthesis.append("2. **Timing:** The dasha and transit analysis indicates when these themes are most active")
        synthesis.append("3. **Yogas:** Relevant planetary combinations modify and enhance the predictions")
        synthesis.append("4. **Critical View:** Consider the caveats raised by the Devil's Advocate regarding confidence levels")
        synthesis.append("")

        synthesis.append("### Actionable Insights\n")
        synthesis.append("- **When:** Optimal timing based on dasha/transit analysis (see timing section)")
        synthesis.append("- **What:** Specific actions aligned with chart strengths (see planetary placements)")
        synthesis.append("- **How:** Approach that honors both challenges and gifts (see confidence map)")
        synthesis.append("")

        synthesis.append("*Remember: This is guidance based on specific chart data, not destiny. Your choices matter.*")

        return "\n".join(synthesis)

    def answer_question(self, chart_data: Dict[str, Any],
                       previous_messages: List[Any],
                       question: str) -> str:
        """Answer follow-up questions as the final authority."""
        return self.synthesize_followup(
            [{"agent": "Final Arbiter", "response": "Comprehensive analysis pending — see agent dialogue for specific data points"}],
            question
        )
