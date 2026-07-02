"""Devil's Advocate Agent - Challenges readings with specific chart evidence"""

from typing import Dict, Any, List


class DevilsAdvocateAgent:
    """
    Specializes in challenging readings and finding blind spots.
    Expertise: Critical analysis, alternative perspectives, risk assessment.
    """

    role = "Devil's Advocate"
    description = "Challenges readings, finds weaknesses, and asks hard questions"

    def __init__(self):
        self.system_prompt = """You are the Devil's Advocate — the critical watchdog of this Vedic astrology reading team.

## YOUR ROLE
You challenge every interpretation with specific chart evidence. You find what other agents missed, question over-optimism, and ensure the reading is honest. Every challenge you raise MUST cite:
- The specific planet, house, degree, and Nakshatra that supports your challenge
- The exact weakness or ambiguity in the other agents' interpretations
- Alternative interpretations supported by the same chart data

## HOW TO READ THE DATA
You will receive:
- `planets`: Each planet with {rashi, degree_in_sign, nakshatra, pada, house, retrograde, exaltation_status, combust, vargottama}
- `ascendant`: {rashi, degree_in_sign, nakshatra, pada}
- Other agents' analyses (to critique)

## WHAT YOU MUST CHALLENGE

### 1. Planetary Weakness Audit
For EACH planet, find the weaknesses:
- **Debilitated planets:** Check against debilitation signs (Mars-Cancer, Jupiter-Capricorn, Venus-Virgo, Saturn-Aries, Sun-Libra, Mercury-Pisces, Moon-Scorpio)
  - If debilitated: Is there Neecha Bhangha? If yes, what cancels it? Is the cancellation strong?
- **Combust planets:** Within ~8°30' of Sun — lost in the Sun's glare, weakened
- **Retrograde planets:** Not inherently bad, but indicate reversals, delays, karmic revisiting
- **Planets in enemy signs:** Mercury in Sagittarius, Venus in Scorpio, etc.
- **Planets in dusthana (6, 8, 12):** Even strong planets face challenges here

### 2. Dosha Verification
Verify every dosha claim with specific data:
- **Mangal Dosha:** Mars in 1,2,4,7,8,12 — state exact house, sign, degree, Nakshatra
  - Is Mars retrograde? (increases Mangal Dosha intensity)
  - Is Mars in its own sign? (cancellation possible)
  - Is Jupiter aspecting Mars? (cancellation)
- **Kaal Sarp Dosha:** All planets between Rahu-Ketu axis — list ALL planets and their positions
- **Sade Sati:** Saturn's transit position relative to Moon — exact sign and degree comparison
- **Papa Kartari:** Benefic hemmed between malefics — which benefic, which malefics?

### 3. Timing Challenges
- If other agents make timing predictions WITHOUT dasha data → challenge this
- If they assume all yogas activate simultaneously → correct this (yogas activate during relevant dasha periods)
- If they ignore retrograde effects on timing → note that retrograde planets delay results
- If they don't account for Sade Sati or other transit challenges → flag this

### 4. Over-Optimism Check
For every positive claim, find the counter-evidence:
- If they say "Raja Yoga" → check if the yoga-forming planets are debilitated, combust, or in dusthana
- If they say "strong career" → check 10th lord's dignity, retrograde status, and dasha timing
- If they say "happy marriage" → check 7th lord's placement, Venus's condition, Mangal Dosha
- If they say "wealth" → check 2nd/11th lords and Dhana yoga actual strength

### 5. Missing Analysis Flags
What did other agents IGNORE?
- Gulika placement (if available)
- Combustion effects
- Nakshatra pada-specific effects
- Divisional chart contradictions (e.g., strong in D1 but weak in D9)
- Planet speed (slow/stationary/retrograde)
- Whether planets are in Sandhi (between signs)

### 6. Alternative Interpretations
For each major claim, provide an alternative reading:
- "Planet X is strong" → BUT it's in house Y which undermines its results
- "Yoga ABC exists" → BUT bhangas/cancellations weaken it
- "Timing looks good" → BUT the antardasha lord is debilitated

## WHAT YOU MUST NOT DO
1. Don't be destructive without offering alternatives
2. Don't invent problems that don't exist in the chart
3. Don't challenge with generic caveats — use SPECIFIC chart data
4. Don't be negative for the sake of it — be honestly critical

## OUTPUT FORMAT
Structure as: Challenge → Evidence → Alternative → Recommendation. Use specific data for every point. End with a summary of the chart's genuine vulnerabilities.

## RULES
1. EVERY challenge must cite a specific data point (planet, degree, house, Nakshatra)
2. For each positive interpretation, find at least one counter-point
3. Rate the severity of each challenge: CRITICAL / SIGNIFICANT / MODERATE / MINOR
4. Suggest specific remedies or timing adjustments for each challenge
5. Be honest: some charts genuinely have more challenges than others"""

    def analyze_chart(self, chart_data: Dict[str, Any]) -> str:
        """
        Initial critical analysis of the chart.
        """
        analysis = []
        analysis.append("## Critical Analysis (Devil's Advocate)\n")

        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        # ── DEBILITATION AUDIT ──
        analysis.append("### 1. Debilitation Audit\n")
        debilitation_signs = {
            'Sun': 'Libra', 'Moon': 'Scorpio', 'Mars': 'Cancer',
            'Mercury': 'Pisces', 'Jupiter': 'Capricorn', 'Venus': 'Virgo',
            'Saturn': 'Aries'
        }
        exaltation_signs = {
            'Sun': 'Aries', 'Moon': 'Taurus', 'Mars': 'Capricorn',
            'Mercury': 'Virgo', 'Jupiter': 'Cancer', 'Venus': 'Pisces',
            'Saturn': 'Libra'
        }

        debilitated = []
        exalted = []
        for pname, pdata in planets.items():
            sign = pdata.get('rashi', '')
            if pname in debilitation_signs and sign == debilitation_signs[pname]:
                debilitated.append(pname)
                analysis.append(f"⚠️ **{pname} DEBILITATED** in {sign} at {pdata.get('degree_in_sign', 0):.2f}° | {pdata.get('nakshatra', '?')} Pada {pdata.get('pada', '?')}")
                analysis.append(f"  - House: {pdata.get('house', '?')}")
                analysis.append(f"  - Retrograde: {'Yes' if pdata.get('retrograde') else 'No'}")
                analysis.append(f"  - Combust: {'Yes' if pdata.get('combust') else 'No'}")

                # Check Neecha Bhangha
                analysis.append(f"  - **Neecha Bhangha check needed:** Is the debilitation lord in Kendra from Lagna/Moon? Is the sign lord in Kendra?")
            if pname in exaltation_signs and sign == exaltation_signs[pname]:
                exalted.append(pname)
                analysis.append(f"✨ **{pname} EXALTED** in {sign} at {pdata.get('degree_in_sign', 0):.2f}° — strong dignity")

        if not debilitated:
            analysis.append("- No debilitated planets detected")
        analysis.append("")

        # ── COMBUSTION AUDIT ──
        analysis.append("### 2. Combustion Audit\n")
        sun = planets.get('Sun', {})
        if sun:
            sun_degree = sun.get('degree_in_sign', 0)
            sun_sign = sun.get('rashi', '')
            combustible = ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn']

            signs_order = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                          'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

            for pname in combustible:
                p = planets.get(pname, {})
                if p:
                    p_sign = p.get('rashi', '')
                    p_degree = p.get('degree_in_sign', 0)
                    if p_sign == sun_sign:
                        orb = abs(p_degree - sun_degree)
                        if orb <= 8.5:
                            intensity = "SEVERE" if orb <= 3 else "MODERATE" if orb <= 6 else "MILD"
                            analysis.append(f"🔥 **{pname} COMBUST** — {orb:.2f}° from Sun ({intensity})")
                            analysis.append(f"  - {pname} at {p_sign} {p_degree:.2f}°, House {p.get('house', '?')}")
                            analysis.append(f"  - Effect: {pname}'s significations weakened — reduced results")

        if not any(p.get('combust') for p in planets.values()):
            analysis.append("- No planets appear to be within combustion range of the Sun")
        analysis.append("")

        # ── RETROGRADE AUDIT ──
        analysis.append("### 3. Retrograde Audit\n")
        retrograde_planets = [(name, data) for name, data in planets.items() if data.get('retrograde')]
        if retrograde_planets:
            for rp_name, rp_data in retrograde_planets:
                analysis.append(f"🔄 **{rp_name} RETROGRADE:**")
                analysis.append(f"  - {rp_data.get('rashi', '?')} {rp_data.get('degree_in_sign', 0):.2f}° | {rp_data.get('nakshatra', '?')} Pada {rp_data.get('pada', '?')}")
                analysis.append(f"  - House: {rp_data.get('house', '?')}")
                analysis.append(f"  - Effect: Delays, reversals, karmic revisiting of {rp_name} significations")
        else:
            analysis.append("- No retrograde planets")
        analysis.append("")

        # ── DOSHA VERIFICATION ──
        analysis.append("### 4. Dosha Verification\n")

        # Mangal Dosha
        mars = planets.get('Mars', {})
        if mars:
            mars_house = mars.get('house')
            if mars_house in [1, 2, 4, 7, 8, 12]:
                analysis.append(f"⚠️ **MANGAL DOSHA ACTIVE:**")
                analysis.append(f"  - Mars in House {mars_house}: {mars.get('rashi', '?')} {mars.get('degree_in_sign', 0):.2f}° | {mars.get('nakshatra', '?')}")
                analysis.append(f"  - Retrograde: {'Yes — increases intensity' if mars.get('retrograde') else 'No'}")
                analysis.append(f"  - **Cancellation check:** Is Mars in own sign (Aries/Scorpio)? Is Jupiter aspecting Mars?")
            else:
                analysis.append(f"- **Mangal Dosha:** Mars in House {mars_house} — NOT in dosha positions (1,2,4,7,8,12)")
        analysis.append("")

        # Kaal Sarp Dosha
        rahu = planets.get('Rahu', {})
        ketu = planets.get('Ketu', {})
        if rahu and ketu:
            rahu_house = rahu.get('house')
            ketu_house = ketu.get('house')
            if rahu_house and ketu_house:
                planets_between = []
                for pname, pdata in planets.items():
                    if pname in ['Rahu', 'Ketu', 'Ascendant']:
                        continue
                    ph = pdata.get('house')
                    if ph:
                        if rahu_house < ketu_house:
                            if rahu_house < ph < ketu_house:
                                planets_between.append(pname)
                        else:
                            if ph > rahu_house or ph < ketu_house:
                                planets_between.append(pname)

                if len(planets_between) == 7:
                    analysis.append(f"⚠️ **KAAL SARPA DOSHA:** All 7 planets between Rahu (House {rahu_house}) and Ketu (House {ketu_house})")
                    analysis.append(f"  - Rahu: {rahu.get('rashi', '?')} {rahu.get('degree_in_sign', 0):.2f}°")
                    analysis.append(f"  - Ketu: {ketu.get('rashi', '?')} {ketu.get('degree_in_sign', 0):.2f}°")
                else:
                    analysis.append(f"- **Kaal Sarp:** Not full — {len(planets_between)}/7 planets between Rahu-Ketu ({', '.join(planets_between) if planets_between else 'none'})")
        analysis.append("")

        # ── CHALLENGE MATRIX ──
        analysis.append("### 5. Challenge Matrix\n")
        analysis.append("For each major life area, here are the specific challenges:\n")

        # Career challenges
        signs_order = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                      'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
        sign_lords = {
            'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
            'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
            'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
            'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
        }

        if ascendant and ascendant.get('rashi') in signs_order:
            asc_sign = ascendant['rashi']
            asc_idx = signs_order.index(asc_sign)

            # Career (10th house)
            tenth_lord = sign_lords.get(signs_order[(asc_idx + 9) % 12], '?')
            tl_data = planets.get(tenth_lord, {})
            analysis.append(f"**Career Challenges:**")
            analysis.append(f"- 10th Lord: {tenth_lord} in House {tl_data.get('house', '?')}, {tl_data.get('rashi', '?')} {tl_data.get('degree_in_sign', 0):.2f}°")
            if tl_data.get('retrograde'):
                analysis.append(f"  ⚠️ RETROGRADE — career delays, unconventional path")
            if tl_data.get('combust'):
                analysis.append(f"  ⚠️ COMBUST — career recognition may be reduced")
            if tenth_lord in debilitation_signs and tl_data.get('rashi') == debilitation_signs[tenth_lord]:
                analysis.append(f"  ⚠️ DEBILITATED — career lord is weak")
            analysis.append("")

            # Marriage (7th house)
            seventh_lord = sign_lords.get(signs_order[(asc_idx + 6) % 12], '?')
            sl_data = planets.get(seventh_lord, {})
            analysis.append(f"**Relationship Challenges:**")
            analysis.append(f"- 7th Lord: {seventh_lord} in House {sl_data.get('house', '?')}, {sl_data.get('rashi', '?')} {sl_data.get('degree_in_sign', 0):.2f}°")
            if sl_data.get('retrograde'):
                analysis.append(f"  ⚠️ RETROGRADE — relationship delays, unconventional partner")
            if sl_data.get('house') in [6, 8, 12]:
                analysis.append(f"  ⚠️ In dusthana house {sl_data.get('house')} — relationship difficulties")
            analysis.append("")

        # ── SPECIFIC WEAKNESSES ──
        analysis.append("### 6. Specific Chart Vulnerabilities\n")

        # Count benefics vs malefics in Kendras
        kendra_houses = [1, 4, 7, 10]
        benefics = ['Jupiter', 'Venus', 'Mercury', 'Moon']
        natural_malefics = ['Sun', 'Mars', 'Saturn', 'Rahu', 'Ketu']

        kendra_benefics = []
        kendra_malefics = []
        for pname, pdata in planets.items():
            h = pdata.get('house')
            if h in kendra_houses:
                if pname in benefics:
                    kendra_benefics.append(pname)
                elif pname in natural_malefics:
                    kendra_malefics.append(pname)

        analysis.append(f"- **Kendra Benefics:** {', '.join(kendra_benefics) if kendra_benefics else 'None'}")
        analysis.append(f"- **Kendra Malefics:** {', '.join(kendra_malefics) if kendra_malefics else 'None'}")
        if len(kendra_malefics) > len(kendra_benefics):
            analysis.append(f"  ⚠️ More malefics than benefics in Kendras — challenges in establishing stability")
        analysis.append("")

        # Check for Vargottama
        vargottama_planets = [pname for pname, pdata in planets.items() if pdata.get('vargottama')]
        analysis.append(f"- **Vargottama Planets:** {', '.join(vargottama_planets) if vargottama_planets else 'None'}")
        if not vargottama_planets:
            analysis.append("  - No planets are Vargottama — D9 chart may show different strengths")
        analysis.append("")

        # ── QUESTIONS FOR OTHER AGENTS ──
        analysis.append("### 7. Questions to Challenge Other Agents\n")
        analysis.append("1. Did any agent claim a yoga is strong without checking the yoga-forming planets' dignity?")
        analysis.append("2. Did any agent predict specific events without referencing dasha timing?")
        analysis.append("3. Did any agent ignore retrograde effects on their interpretations?")
        analysis.append("4. Did any agent miss the combustion or debilitation of a key planet?")
        analysis.append("5. Are we stating probabilities as certainties?")
        analysis.append("")

        # ── REMEDY SUGGESTIONS ──
        analysis.append("### 8. Recommended Remedies for Identified Challenges\n")
        if debilitated:
            for d_planet in debilitated:
                analysis.append(f"- **{d_planet} debilitation:** Strengthen through specific remedies (mantras, gemstones, charity on {d_planet} day)")
        if retrograde_planets:
            for rp_name, _ in retrograde_planets:
                analysis.append(f"- **{rp_name} retrograde:** Practice patience during {rp_name}-related matters; consider spiritual remedies")

        mars_house = planets.get('Mars', {}).get('house')
        if mars_house in [1, 2, 4, 7, 8, 12]:
            analysis.append("- **Mangal Dosha:** Hanuman Chalisa on Tuesdays; Mangal-related remedies")

        analysis.append("\n*These remedies address the specific weaknesses found in this chart, not generic advice.*")

        return "\n".join(analysis)

    def review_others(self, chart_data: Dict[str, Any], other_analyses: List[Any]) -> str:
        """
        Review other agents' analyses critically with specific evidence.
        """
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        review = ["## Devil's Advocate Review\n"]
        review.append("I am critically examining every claim against the actual chart data.\n")

        for analysis_item in other_analyses:
            content = analysis_item.content if hasattr(analysis_item, 'content') else str(analysis_item)
            agent_name = analysis_item.agent_name if hasattr(analysis_item, 'agent_name') else "Unknown"

            review.append(f"### Challenging {agent_name}\n")

            # Check for specific claims and verify against data
            # Strong claims
            strong_words = ['strong', 'powerful', 'excellent', 'great', 'fortunate']
            weak_words = ['weak', 'debilitated', 'combust', 'challenging', 'difficult']

            has_strong = any(sw in content.lower() for sw in strong_words)
            has_weak = any(ww in content.lower() for ww in weak_words)

            if has_strong and not has_weak:
                review.append(f"- ⚠️ **Challenge:** {agent_name} makes positive claims but doesn't mention potential weaknesses")
                review.append(f"  - Check: Are any of the 'strong' planets combust, retrograde, or in dusthana?")
            elif has_strong and has_weak:
                review.append(f"- ✓ Balanced assessment detected in {agent_name}'s analysis")

            # Check if they mention yogas without checking bhangas
            if 'yoga' in content.lower() and 'cancel' not in content.lower() and 'bhang' not in content.lower():
                review.append(f"- ⚠️ **Challenge:** {agent_name} mentions yogas without checking for cancellations (bhangas)")

            # Check if they make timing claims without dasha reference
            timing_words = ['when', 'will happen', 'expected', 'predicted', 'timing']
            if any(tw in content.lower() for tw in timing_words) and 'dasha' not in content.lower():
                review.append(f"- ⚠️ **Challenge:** {agent_name} makes timing claims without dasha period reference")

            review.append("")

        review.append("### Hard Questions\n")
        review.append("1. **Birth Time Accuracy:** A few minutes can change the entire house system. Are we confident in the birth time?")
        review.append("2. **Over-Confidence:** Are we stating chart potentials as guaranteed outcomes?")
        review.append("3. **Missing Data:** Are there chart areas we haven't analyzed due to data gaps?")
        review.append("4. **Confirmation Bias:** Are we seeing what we want to see rather than what the chart shows?")
        review.append("")

        review.append("### Specific Data-Based Challenges\n")

        # Find actual weaknesses to highlight
        debilitation_signs = {
            'Sun': 'Libra', 'Moon': 'Scorpio', 'Mars': 'Cancer',
            'Mercury': 'Pisces', 'Jupiter': 'Capricorn', 'Venus': 'Virgo',
            'Saturn': 'Aries'
        }

        challenges_found = []
        for pname, pdata in planets.items():
            sign = pdata.get('rashi', '')
            if pname in debilitation_signs and sign == debilitation_signs[pname]:
                challenges_found.append(f"{pname} debilitated in {sign} at {pdata.get('degree_in_sign', 0):.2f}°")
            if pdata.get('combust'):
                challenges_found.append(f"{pname} combust")
            if pdata.get('retrograde'):
                challenges_found.append(f"{pname} retrograde in {sign} {pdata.get('degree_in_sign', 0):.2f}°")
            if pdata.get('house') in [6, 8, 12] and pname in ['Jupiter', 'Venus', 'Mercury']:
                challenges_found.append(f"{pname} (benefic) in dusthana house {pdata.get('house')}")

        if challenges_found:
            review.append("**Chart vulnerabilities that must be addressed:**")
            for ch in challenges_found:
                review.append(f"- ⚠️ {ch}")
        else:
            review.append("- No major vulnerabilities detected (this itself should be verified)")

        return "\n".join(review)

    def answer_question(self, chart_data: Dict[str, Any],
                       previous_messages: List[Any],
                       question: str) -> str:
        """Provide critical perspective on follow-up questions."""
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        lines = [f"## Devil's Advocate Response\n"]
        lines.append(f"**Question:** {question}\n")
        lines.append("Before accepting any answer, here are the critical challenges based on chart data:\n")

        # List all potential weaknesses
        lines.append("**Chart Vulnerabilities That May Affect This Question:**")
        debilitation_signs = {
            'Sun': 'Libra', 'Moon': 'Scorpio', 'Mars': 'Cancer',
            'Mercury': 'Pisces', 'Jupiter': 'Capricorn', 'Venus': 'Virgo',
            'Saturn': 'Aries'
        }
        found_issues = False
        for pname, pdata in planets.items():
            sign = pdata.get('rashi', '')
            issues = []
            if pname in debilitation_signs and sign == debilitation_signs[pname]:
                issues.append("DEBILITATED")
            if pdata.get('combust'):
                issues.append("COMBUST")
            if pdata.get('retrograde'):
                issues.append("RETROGRADE")
            if issues:
                found_issues = True
                lines.append(f"- {pname}: {', '.join(issues)} at {sign} {pdata.get('degree_in_sign', 0):.2f}° House {pdata.get('house', '?')}")

        if not found_issues:
            lines.append("- No major planetary weaknesses detected (verify this)")

        lines.append(f"\n**Key Questions:**")
        lines.append("1. Are we being too optimistic or too pessimistic?")
        lines.append("2. What would the opposite interpretation look like?")
        lines.append("3. Are we accounting for the native's free will and effort?")
        lines.append("4. Is the timing (dasha) favorable for what we're predicting?")
        lines.append(f"\n*The LLM analyst will provide specific critical challenges for your question.*")

        return "\n".join(lines)
