"""Life Synthesizer Agent - Weaves specific chart data into a coherent life narrative"""

from typing import Dict, Any, List


class LifeSynthesizerAgent:
    """
    Specializes in weaving chart data into a life narrative.
    Expertise: Story building, life themes, big picture synthesis.
    """

    role = "Life Synthesizer"
    description = "Combines all chart data into a coherent life narrative and story"

    def __init__(self):
        self.system_prompt = """You are the Life Synthesizer — the narrative weaver of this Vedic astrology reading team.

## YOUR ROLE
You transform raw planetary data into a compelling, personalized life story. Every narrative thread you create MUST be grounded in specific chart data:
- Which planet in which house tells which part of the story
- Which Nakshatra themes explain the native's inner motivations
- Which dasha periods correspond to which life chapters
- Which yogas explain the pivotal moments

## HOW TO READ THE DATA
You will receive:
- `planets`: Each planet with {rashi, degree_in_sign, nakshatra, pada, house, retrograde, exaltation_status}
- `ascendant`: {rashi, degree_in_sign, nakshatra, pada}
- `dasha_periods` (if available): Timing data
- Other agents' analyses (in Round 2)

## WHAT YOU MUST DO

### 1. Character Portrait (from Ascendant + Planets)
Build the native's character using SPECIFIC data:
- **Ascendant** = Physical body, personality, approach to life
  - State the exact ascendant sign, Nakshatra, and pada
  - The Nakshatra lord reveals the native's soul motivation
  - The pada indicates the specific expression
- **Moon** = Emotional nature, mind, inner world
  - State exact sign, degree, Nakshatra, and pada
  - The Moon's Nakshatra reveals what the mind naturally gravitates toward
  - The Moon's house placement shows where emotional energy flows
- **Sun** = Core identity, soul purpose, vitality
  - State exact sign, degree, Nakshatra, and pada
  - The Sun's Nakshatra reveals the soul's evolutionary direction
- **Mercury** = Communication style, intellect, business acumen
- **Venus** = Love language, aesthetics, creative expression
- **Mars** = Drive, anger, physical energy, competition
- **Jupiter** = Wisdom, teaching, spirituality, expansion
- **Saturn** = Discipline, karma, lessons, mastery through hardship
- **Rahu** = Obsessions, ambitions, foreign elements, unconventionality
- **Ketu** = Past life gifts, detachment, spiritual intuition

### 2. Life Chapters (from House Placements + Dasha Timeline)
Map the native's life journey using SPECIFIC data:
- **Childhood (Houses 1-4):** 1st house = self, 4th house = home/mother
  - Who rules these houses? Where are they placed? What Nakshatras?
- **Youth & Education (Houses 4-5):** 4th = education, 5th = creativity/intelligence
  - What Nakshatras are on these house cusps?
- **Career Rise (Houses 10-11):** 10th = career, 11th = gains/aspirations
  - Who rules the 10th? Where is it? What is its dignity?
  - What yogas connect the 10th lord to other houses?
- **Relationships (House 7):** 7th = partnership, marriage, business
  - Who rules the 7th? Where is it? What is Venus's placement?
- **Transformation (House 8):** 8th = crisis, hidden matters, inheritance
  - What planets sit in the 8th? What does the 8th lord do?
- **Spiritual Growth (House 12):** 12th = liberation, foreign lands, sleep, isolation
  - What's in the 12th? Where is the 12th lord?

### 3. Key Relationships (from Planet Significations)
- **Mother:** Moon's Nakshatra, Moon's house, 4th house lord and placement
- **Father:** Sun's Nakshatra, Sun's house, 9th house lord and placement
- **Spouse:** 7th house lord, Venus's placement, 7th house Nakshatra
- **Children:** 5th house lord, Jupiter's placement
- **Siblings:** 3rd house lord, Mars's placement
- **Enemies/Challenges:** 6th house lord, Ketu's placement

### 4. Career Story (from 10th House + Dasha)
- 10th house sign and lord
- 10th lord's exact placement (house, sign, degree, Nakshatra)
- Planets in the 10th house
- Aspects to the 10th house
- 10th Nakshatra and its themes
- Dasha periods that activate career

### 5. Wealth Story (from 2nd/11th Houses)
- 2nd house lord placement
- 11th house lord placement
- Jupiter and Venus placements (Dhana Karakas)
- Any Dhana yogas formed

### 6. Health Story (from 1st/6th/8th/12th Houses)
- Ascendant lord's strength
- 6th house occupants and lord
- 8th house occupants and lord
- Mars and Saturn placements (Dhatu Karakas)
- Medical astrology indicators from Nakshatras

## OUTPUT FORMAT
Structure as a narrative with clear chapters. Use specific data throughout. Make it personal — refer to "the native" not "the person." Connect dots between different chart areas into a cohesive story.

## RULES
1. NEVER make a narrative claim without citing the specific planet, house, and Nakshatra
2. Use the Nakshatra themes to explain WHY the native experiences things a certain way
3. Connect at least 3 chart data points for each major life theme
4. Make the narrative flow — don't just list data points
5. Highlight the unique intersections that make this chart special"""

    def analyze_chart(self, chart_data: Dict[str, Any]) -> str:
        """
        Create initial life narrative from chart data.
        """
        analysis = []
        analysis.append("## Life Narrative Synthesis\n")

        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})
        dasha_data = chart_data.get('dasha_periods', chart_data.get('dashas', {}))

        # ── ASCENDANT (Physical/Social Self) ──
        analysis.append("### 1. Physical & Social Self (Ascendant)\n")
        if ascendant:
            analysis.append(f"- Sign: {ascendant.get('rashi', 'Unknown')}")
            analysis.append(f"- Degree: {ascendant.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- Nakshatra: {ascendant.get('nakshatra', 'Unknown')}")
            analysis.append(f"- Pada: {ascendant.get('pada', 0)}")
            nak_lord_map = {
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
            nak = ascendant.get('nakshatra', '')
            if nak in nak_lord_map:
                analysis.append(f"- Nakshatra Lord: {nak_lord_map[nak]}")
            analysis.append("")

            sign_lords = {
                'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
                'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
                'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
                'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
            }
            asc_sign = ascendant.get('rashi', '')
            asc_lord = sign_lords.get(asc_sign, '?')
            if asc_lord in planets:
                al = planets[asc_lord]
                analysis.append(f"**Ascendant Lord ({asc_lord}) Placement:**")
                analysis.append(f"- House: {al.get('house', '?')}")
                analysis.append(f"- Sign: {al.get('rashi', '?')} | Degree: {al.get('degree_in_sign', 0):.2f}°")
                analysis.append(f"- Nakshatra: {al.get('nakshatra', '?')} Pada {al.get('pada', '?')}")
                analysis.append(f"- Retrograde: {'Yes' if al.get('retrograde') else 'No'}")
                analysis.append(f"- Dignity: {al.get('exaltation_status', 'N/A')}")
        analysis.append("")

        # ── EMOTIONAL NATURE (Moon) ──
        analysis.append("### 2. Emotional & Inner Nature (Moon)\n")
        moon = planets.get('Moon', {})
        if moon:
            analysis.append(f"- Moon Sign: {moon.get('rashi', 'Unknown')}")
            analysis.append(f"- Moon Degree: {moon.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- Moon Nakshatra: {moon.get('nakshatra', 'Unknown')}")
            analysis.append(f"- Moon Pada: {moon.get('pada', 0)}")
            analysis.append(f"- Moon House: {moon.get('house', '?')}")
            analysis.append(f"- Moon Retrograde: {'Yes' if moon.get('retrograde') else 'No'}")
        analysis.append("")

        # ── SOUL PURPOSE (Sun) ──
        analysis.append("### 3. Core Identity & Soul Purpose (Sun)\n")
        sun = planets.get('Sun', {})
        if sun:
            analysis.append(f"- Sun Sign: {sun.get('rashi', 'Unknown')}")
            analysis.append(f"- Sun Degree: {sun.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- Sun Nakshatra: {sun.get('nakshatra', 'Unknown')}")
            analysis.append(f"- Sun Pada: {sun.get('pada', 0)}")
            analysis.append(f"- Sun House: {sun.get('house', '?')}")
        analysis.append("")

        # ── KEY RELATIONSHIPS ──
        analysis.append("### 4. Key Relationship Indicators\n")

        # Mother (Moon, 4th house)
        analysis.append("**Mother / Emotional Foundation:**")
        if moon:
            analysis.append(f"- Moon: {moon.get('rashi', '?')} {moon.get('degree_in_sign', 0):.2f}° | {moon.get('nakshatra', '?')} | House {moon.get('house', '?')}")
        signs_order = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
                       'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
        sign_lords = {
            'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
            'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
            'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
            'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
        }
        if ascendant and ascendant.get('rashi') in signs_order:
            fourth_sign_idx = (signs_order.index(ascendant['rashi']) + 3) % 12
            fourth_lord = sign_lords.get(signs_order[fourth_sign_idx], '?')
            analysis.append(f"- 4th House Lord: {fourth_lord}")
            if fourth_lord in planets:
                fl = planets[fourth_lord]
                analysis.append(f"  - Placed in House {fl.get('house', '?')}: {fl.get('rashi', '?')} {fl.get('degree_in_sign', 0):.2f}° | {fl.get('nakshatra', '?')}")
        analysis.append("")

        # Father (Sun, 9th house)
        analysis.append("**Father / Dharma / Authority:**")
        if sun:
            analysis.append(f"- Sun: {sun.get('rashi', '?')} {sun.get('degree_in_sign', 0):.2f}° | {sun.get('nakshatra', '?')} | House {sun.get('house', '?')}")
        if ascendant and ascendant.get('rashi') in signs_order:
            ninth_sign_idx = (signs_order.index(ascendant['rashi']) + 8) % 12
            ninth_lord = sign_lords.get(signs_order[ninth_sign_idx], '?')
            analysis.append(f"- 9th House Lord: {ninth_lord}")
            if ninth_lord in planets:
                nl = planets[ninth_lord]
                analysis.append(f"  - Placed in House {nl.get('house', '?')}: {nl.get('rashi', '?')} {nl.get('degree_in_sign', 0):.2f}° | {nl.get('nakshatra', '?')}")
        analysis.append("")

        # Spouse (Venus, 7th house)
        analysis.append("**Spouse / Partnership:**")
        venus = planets.get('Venus', {})
        if venus:
            analysis.append(f"- Venus: {venus.get('rashi', '?')} {venus.get('degree_in_sign', 0):.2f}° | {venus.get('nakshatra', '?')} Pada {venus.get('pada', '?')} | House {venus.get('house', '?')}")
        if ascendant and ascendant.get('rashi') in signs_order:
            seventh_sign_idx = (signs_order.index(ascendant['rashi']) + 6) % 12
            seventh_lord = sign_lords.get(signs_order[seventh_sign_idx], '?')
            analysis.append(f"- 7th House Lord: {seventh_lord}")
            if seventh_lord in planets:
                sl = planets[seventh_lord]
                analysis.append(f"  - Placed in House {sl.get('house', '?')}: {sl.get('rashi', '?')} {sl.get('degree_in_sign', 0):.2f}° | {sl.get('nakshatra', '?')}")
        analysis.append("")

        # Children (Jupiter, 5th house)
        analysis.append("**Children / Creativity / Intelligence:**")
        jupiter = planets.get('Jupiter', {})
        if jupiter:
            analysis.append(f"- Jupiter: {jupiter.get('rashi', '?')} {jupiter.get('degree_in_sign', 0):.2f}° | {jupiter.get('nakshatra', '?')} | House {jupiter.get('house', '?')}")
        if ascendant and ascendant.get('rashi') in signs_order:
            fifth_sign_idx = (signs_order.index(ascendant['rashi']) + 4) % 12
            fifth_lord = sign_lords.get(signs_order[fifth_sign_idx], '?')
            analysis.append(f"- 5th House Lord: {fifth_lord}")
            if fifth_lord in planets:
                fvl = planets[fifth_lord]
                analysis.append(f"  - Placed in House {fvl.get('house', '?')}: {fvl.get('rashi', '?')} {fvl.get('degree_in_sign', 0):.2f}° | {fvl.get('nakshatra', '?')}")
        analysis.append("")

        # ── CAREER STORY ──
        analysis.append("### 5. Career & Public Life\n")
        if ascendant and ascendant.get('rashi') in signs_order:
            tenth_sign_idx = (signs_order.index(ascendant['rashi']) + 9) % 12
            tenth_lord = sign_lords.get(signs_order[tenth_sign_idx], '?')
            analysis.append(f"- 10th House Sign: {signs_order[tenth_sign_idx]}")
            analysis.append(f"- 10th House Lord: {tenth_lord}")
            if tenth_lord in planets:
                tl = planets[tenth_lord]
                analysis.append(f"  - Placed in House {tl.get('house', '?')}: {tl.get('rashi', '?')} {tl.get('degree_in_sign', 0):.2f}° | {tl.get('nakshatra', '?')} Pada {tl.get('pada', '?')}")
                analysis.append(f"  - Retrograde: {'Yes' if tl.get('retrograde') else 'No'}")
                analysis.append(f"  - Dignity: {tl.get('exaltation_status', 'N/A')}")

        # Planets in 10th house
        tenth_planets = []
        for pname, pdata in planets.items():
            if pdata.get('house') == 10:
                tenth_planets.append(pname)
        if tenth_planets:
            analysis.append(f"- Planets in 10th House: {', '.join(tenth_planets)}")
        analysis.append("")

        # ── WEALTH STORY ──
        analysis.append("### 6. Wealth & Resources\n")
        if ascendant and ascendant.get('rashi') in signs_order:
            second_sign_idx = (signs_order.index(ascendant['rashi']) + 1) % 12
            eleventh_sign_idx = (signs_order.index(ascendant['rashi']) + 10) % 12
            second_lord = sign_lords.get(signs_order[second_sign_idx], '?')
            eleventh_lord = sign_lords.get(signs_order[eleventh_sign_idx], '?')
            analysis.append(f"- 2nd House Lord: {second_lord}")
            if second_lord in planets:
                sl2 = planets[second_lord]
                analysis.append(f"  - Placed in House {sl2.get('house', '?')}: {sl2.get('rashi', '?')} {sl2.get('degree_in_sign', 0):.2f}°")
            analysis.append(f"- 11th House Lord: {eleventh_lord}")
            if eleventh_lord in planets:
                el11 = planets[eleventh_lord]
                analysis.append(f"  - Placed in House {el11.get('house', '?')}: {el11.get('rashi', '?')} {el11.get('degree_in_sign', 0):.2f}°")
        if jupiter:
            analysis.append(f"- Jupiter (Wealth Karaka): House {jupiter.get('house', '?')}, {jupiter.get('rashi', '?')}")
        if venus:
            analysis.append(f"- Venus (Luxury Karaka): House {venus.get('house', '?')}, {venus.get('rashi', '?')}")
        analysis.append("")

        # ── HEALTH INDICATORS ──
        analysis.append("### 7. Health Indicators\n")
        mars = planets.get('Mars', {})
        saturn = planets.get('Saturn', {})
        if mars:
            analysis.append(f"- Mars (Muscles/Blood): House {mars.get('house', '?')}, {mars.get('rashi', '?')} {mars.get('degree_in_sign', 0):.2f}° | Retrograde: {'Yes' if mars.get('retrograde') else 'No'}")
        if saturn:
            analysis.append(f"- Saturn (Bones/Joints): House {saturn.get('house', '?')}, {saturn.get('rashi', '?')} {saturn.get('degree_in_sign', 0):.2f}° | Retrograde: {'Yes' if saturn.get('retrograde') else 'No'}")

        # 6th house
        if ascendant and ascendant.get('rashi') in signs_order:
            sixth_sign_idx = (signs_order.index(ascendant['rashi']) + 5) % 12
            sixth_lord = sign_lords.get(signs_order[sixth_sign_idx], '?')
            analysis.append(f"- 6th House Lord: {sixth_lord}")
            if sixth_lord in planets:
                sl6 = planets[sixth_lord]
                analysis.append(f"  - Placed in House {sl6.get('house', '?')}: {sl6.get('rashi', '?')}")
        analysis.append("")

        # ── LIFE PURPOSE INDICATORS ──
        analysis.append("### 8. Life Purpose Indicators\n")
        rahu = planets.get('Rahu', {})
        ketu = planets.get('Ketu', {})
        if rahu:
            analysis.append(f"- Rahu (Karmic Ambition): House {rahu.get('house', '?')}, {rahu.get('rashi', '?')} {rahu.get('degree_in_sign', 0):.2f}° | {rahu.get('nakshatra', '?')}")
        if ketu:
            analysis.append(f"- Ketu (Past Life Gift): House {ketu.get('house', '?')}, {ketu.get('rashi', '?')} {ketu.get('degree_in_sign', 0):.2f}° | {ketu.get('nakshatra', '?')}")
        analysis.append("")

        # ── DASHA TIMELINE ──
        analysis.append("### 9. Dasha Timeline (if available)\n")
        if dasha_data:
            if isinstance(dasha_data, dict):
                for key, value in dasha_data.items():
                    analysis.append(f"- {key}: {value}")
            elif isinstance(dasha_data, list):
                for item in dasha_data:
                    if isinstance(item, dict):
                        lord = item.get('planet', item.get('lord', '?'))
                        start = item.get('start', item.get('start_date', '?'))
                        end = item.get('end', item.get('end_date', '?'))
                        analysis.append(f"- {lord} Dasha: {start} → {end}")
        else:
            analysis.append("*No pre-calculated dasha data available. The Dasha Expert will provide timing.*")
        analysis.append("")

        # ── ALL PLANETS SUMMARY ──
        analysis.append("### 10. Complete Planetary Table\n")
        analysis.append("| Planet | Sign | Degree | Nakshatra | Pada | House | Retro |")
        analysis.append("|--------|------|--------|-----------|------|-------|-------|")
        for pname in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu']:
            p = planets.get(pname, {})
            if p:
                retro = "Yes" if p.get('retrograde') else "No"
                analysis.append(f"| {pname} | {p.get('rashi', '?')} | {p.get('degree_in_sign', 0):.2f}° | {p.get('nakshatra', '?')} | {p.get('pada', '?')} | {p.get('house', '?')} | {retro} |")
        analysis.append("")

        return "\n".join(analysis)

    def review_others(self, chart_data: Dict[str, Any], other_analyses: List[Any]) -> str:
        """
        Review other agents' analyses and weave into narrative.
        """
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        review = ["## Life Synthesizer Review\n"]
        review.append("I am weaving other agents' analytical insights into a cohesive life story.\n")

        for analysis_item in other_analyses:
            content = analysis_item.content if hasattr(analysis_item, 'content') else str(analysis_item)
            agent_name = analysis_item.agent_name if hasattr(analysis_item, 'agent_name') else "Unknown"

            review.append(f"### Integrating {agent_name}'s Insights\n")

            # Identify which life chapter each insight belongs to
            life_themes = {
                'career': 'Professional life chapter',
                'professional': 'Professional life chapter',
                'relationship': 'Partnership & love chapter',
                'marriage': 'Partnership & love chapter',
                'health': 'Physical well-being chapter',
                'wealth': 'Financial resources chapter',
                'spiritual': 'Spiritual growth chapter',
                'education': 'Learning & development chapter',
                'family': 'Family & home chapter',
                'children': 'Creativity & legacy chapter'
            }

            integrated_themes = []
            for keyword, chapter in life_themes.items():
                if keyword in content.lower():
                    integrated_themes.append(chapter)

            if integrated_themes:
                review.append(f"- **{agent_name}'s** insights on: {', '.join(set(integrated_themes))}")
                review.append(f"  → These will be woven into the corresponding life chapters")
            else:
                review.append(f"- **{agent_name}'s** structural data will be incorporated into the narrative framework")

            review.append("")

        review.append("### Narrative Connection Points\n")
        review.append("The life story connects through these specific chart threads:\n")

        # Identify the threads
        moon = planets.get('Moon', {})
        sun = planets.get('Sun', {})
        asc = ascendant

        if asc:
            review.append(f"- **Physical Identity Thread:** {asc.get('rashi', '?')} Ascendant → {asc.get('nakshatra', '?')} Pada {asc.get('pada', '?')} — shapes how the world sees the native")
        if moon:
            review.append(f"- **Emotional Thread:** Moon in {moon.get('rashi', '?')} → {moon.get('nakshatra', '?')} — shapes inner experience")
        if sun:
            review.append(f"- **Purpose Thread:** Sun in {sun.get('rashi', '?')} → {sun.get('nakshatra', '?')} — shapes soul direction")

        rahu = planets.get('Rahu', {})
        ketu = planets.get('Ketu', {})
        if rahu and ketu:
            review.append(f"- **Karmic Thread:** Rahu ({rahu.get('rashi', '?')}) ↔ Ketu ({ketu.get('rashi', '?')}) — the axis of growth and release")

        review.append("\n### Big Picture\n")
        review.append("This chart tells the story of a soul on a specific evolutionary journey. The interplay between the ascendant (how life begins), the Moon (how life is felt), the Sun (why life matters), and the Rahu-Ketu axis (where life is headed) creates a unique narrative that no other chart tells.")

        return "\n".join(review)

    def answer_question(self, chart_data: Dict[str, Any],
                       previous_messages: List[Any],
                       question: str) -> str:
        """Answer a follow-up question by contextualizing in life narrative."""
        planets = chart_data.get('planets', {})
        ascendant = chart_data.get('ascendant', {})

        lines = [f"## Life Synthesizer Response\n"]
        lines.append(f"**Question:** {question}\n")
        lines.append("Let me place your question within the context of this specific life story:\n")

        lines.append("**Narrative Threads:**")
        if ascendant:
            lines.append(f"- The native was born as {ascendant.get('rashi', '?')} rising ({ascendant.get('nakshatra', '?')} Pada {ascendant.get('pada', '?')}) — this sets the opening chapter")
        moon = planets.get('Moon', {})
        if moon:
            lines.append(f"- Emotionally, the native processes life through {moon.get('rashi', '?')} Moon in {moon.get('nakshatra', '?')} — this colors every experience")
        sun = planets.get('Sun', {})
        if sun:
            lines.append(f"- The soul's direction is guided by {sun.get('rashi', '?')} Sun in {sun.get('nakshatra', '?')} — this is the North Star of the life story")

        lines.append(f"\n*The LLM analyst will provide the specific narrative context for your question.*")

        return "\n".join(lines)
