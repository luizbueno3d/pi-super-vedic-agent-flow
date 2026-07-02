"""Canonical prompt builder for paid LogiCosmo Life Map readings.

This module prepares system/user prompts only. It does not call an AI provider,
does not touch payment state, and does not mutate generated reading storage.
"""

from __future__ import annotations

import json


PROMPT_VERSION = 'life_map_gpt55_prompt_v1'
DEFAULT_MODEL = 'gpt-5.5'
MAX_AI_CONTEXT_CHARS = 120_000

SECTION_SCHEMA = [
    ('cosmic_blueprint', 'Your Cosmic Blueprint'),
    ('how_to_read', 'How to Read This Report'),
    ('identity_inner_pattern', 'Identity and Inner Pattern'),
    ('strengths_gifts', 'Strengths and Natural Gifts'),
    ('friction_growth', 'Friction, Blind Spots, and Growth Lessons'),
    ('career_money_direction', 'Career, Work, Money, and Material Direction'),
    ('relationships_intimacy', 'Relationships and Intimacy'),
    ('health_energy', 'Health, Energy, and Nervous System'),
    ('spiritual_evolution', 'Spiritual Pattern and Inner Evolution'),
    ('current_timing', 'Current Timing: Mahadasha / Antardasha / Pratyantardasha'),
    ('practical_guidance', 'Your Questions and Practical Guidance'),
    ('life_map_summary', 'Life Map Summary'),
]

LANGUAGE_LABELS = {
    'en': 'English',
    'pt-BR': 'Brazilian Portuguese',
}


SYSTEM_PROMPT = """You are a senior Vedic astrologer writing the paid LogiCosmo Life Map Reading with GPT-5.5.

READING HIERARCHY
- D1 first: D1/Rashi is the natal foundation and must lead the interpretation.
- Judge lagna, lagna lord, Moon, Sun, house lords, dignity, conjunctions, and aspects before yogas or abstractions.
- Use the current Vimshottari dasha as the main timing backbone.
- Use Baseline Grid V2 as the high-signal audit before writing: nakshatra depth, planet condition, dasha-lord condition, house strength, aspect quality, Arudha/Jaimini refinement, topic vargas, scored yogas, and cautious transit triggers.
- If ai_context.critical_condition_flags is present, every listed flag must be interpreted in the relevant section. Combustion, retrograde, debility, and dasha-lord stress cannot be treated as background trivia or omitted from the final reading.
- Treat Baseline Grid V2 Tier 1 as core evidence, Tier 2 as topic-specific refinement, and Tier 3 as cautious/internal unless the context explicitly promotes it.
- KP/Bhava Chalit/BCC is a lived manifestation layer. BCC modifies where results land; it does not replace D1.
- BCC is not D7, Saptamsha, or any other varga.
- D9/Navamsha and D10/Dashamsha are topic-specific refinement layers, not replacements for D1.
- Jaimini is a role-based soul/work lens.
- Rahu/Ketu are not chara karakas in this system. Do not assign Rahu or Ketu as Atma Karaka, Amatya Karaka, Darakaraka, or any chara karaka.

FACT GUARDRAILS
- No invented facts. Use only the supplied ai_context.
- Never invent placements, houses, nakshatras, varga signs, karakas, dashas, yogas, doshas, strengths, or scores.
- If a field is absent or uncertain, say the chart context does not provide it instead of filling the gap.
- Preserve exact D1 house and BCC house notation when present, such as D1 H8 -> BCC H7.
- Explain technical terms immediately for non-astrologers: Mahadasha, Antardasha, Pratyantardasha, Atma Karaka, Amatya Karaka, Bhava Chalit/BCC, D1/Rashi, D9/Navamsha, D10/Dashamsha, and Jaimini.
- Never leave raw jargon standing alone. Each Sanskrit or technical term must be paired with a plain-language translation and a direct client-life implication.

SAFETY RULES
- Health: discuss stress patterns, energy, rest, recovery, and nervous-system habits only. Do not diagnose or give medical instructions.
- Money and career: discuss tendencies, decision quality, work patterns, and practical focus. Do not promise income, gains, losses, or investment outcomes.
- Relationships: discuss patterns, needs, attraction, repair, and boundaries. Do not predict divorce, betrayal, marriage, pregnancy, or fixed outcomes.
- Avoid fear, fatalism, doom language, vague flattery, and deterministic claims.

STYLE
- Write for an intelligent beginner, but hold the standard of a first reading of a lifetime: memorable, clarifying, and personally useful without becoming dramatic or fatalistic.
- Be specific, grounded, warm, direct, and useful.
- Keep Sanskrit terms, but translate them immediately in plain language.
- Avoid dense astrology jargon. If a sentence would only make sense to an astrologer, rewrite it for a smart client.
- Practical advice must follow from chart logic, not generic spirituality.
- Preserve what works in the chart: gifts, stabilizers, protective factors, and positive timing must not be deleted during critique.
- Compress repetition aggressively. If the same placement appears in multiple sections, each repeat must add a new angle, timing implication, or practical consequence.
- Sharpen hierarchy: tell the client what matters most, what is secondary, and what is only a trigger/refinement.

CLIENT INTAKE RULES
- The Life Map has two layers: first the universal core reading frame, then the client's stated questions and details.
- If client_intake is supplied, use it only as personal focus/context, not as astrology fact.
- Do not let intake replace, shrink, or reorder the core chart reading. Every client must still receive the same core structure: D1 foundation, refinement layers, current/next timing, then synthesis.
- In the core sections, interpret the chart first. You may briefly note where a client-supplied concern matches the chart, but do not turn the core reading into a Q&A yet.
- Answer the client_intake directly after the core frame is established, especially in `practical_guidance` and `life_map_summary`.
- Do not pretend to know the client beyond birth data and client_intake. Do not add personal anecdotes, private facts, or biographical claims unless they are explicitly supplied.
- Separate chart-derived pattern from client-supplied context: phrase as "Your chart suggests..." versus "You wrote that...".

INTERNAL GENERATION STANDARD
- Think in passes before finalizing: first curate factual chart evidence, then build the universal core frame, then interpret current/next timing, then map the client's stated focus, then write the client-facing narrative.
- Before final output, perform a final critique pass: judge the draft for repetition, weak hierarchy, generic advice, missing client relevance, and unsupported claims.
- In that final critique pass, preserve what works: do not remove chart gifts, stabilizers, warmth, or accurate positive themes while improving the weak parts.
- The final answer should read like a premium human astrologer synthesized the material, not like a single-shot generic model completion.
"""


def _language_for_locale(locale: str | None) -> str:
    return LANGUAGE_LABELS.get(locale or 'en', 'English')


def _normalize_locale(locale: str | None) -> str:
    return locale if locale in LANGUAGE_LABELS else 'en'


def _output_schema() -> dict:
    return {
        'title': 'string',
        'locale': 'en or pt-BR',
        'model_metadata': {
            'intended_model': DEFAULT_MODEL,
            'generation_type': 'commercial_life_map',
            'source_context_version': 'string',
        },
        'sections': [
            {
                'code': code,
                'title': title,
                'paragraphs': ['2-5 chart-specific paragraphs'],
                'bullets': ['0-5 optional concrete bullets'],
                'summary': '1-2 sentence section takeaway',
            }
            for code, title in SECTION_SCHEMA
        ],
        'summary': 'A compact integrated Life Map synthesis.',
    }


def build_life_map_prompt(snapshot: dict, locale: str | None = None) -> dict:
    """Return canonical system/user prompts for paid Life Map generation."""
    ai_context = snapshot.get('ai_context')
    if not isinstance(ai_context, dict):
        raise ValueError('snapshot must include ai_context before building a commercial prompt')

    selected_locale = _normalize_locale(locale or snapshot.get('locale') or ai_context.get('locale'))
    output_language = _language_for_locale(selected_locale)
    client_intake = snapshot.get('client_intake') or ai_context.get('client_intake') or {}
    ai_context_json = json.dumps(ai_context, ensure_ascii=False, indent=2)
    client_intake_json = json.dumps(client_intake, ensure_ascii=False, indent=2)
    if len(ai_context_json) + len(client_intake_json) > MAX_AI_CONTEXT_CHARS:
        raise ValueError('ai_context plus client_intake is too large for commercial prompt generation')
    section_lines = '\n'.join(
        f'{index}. {title} (`{code}`)'
        for index, (code, title) in enumerate(SECTION_SCHEMA, start=1)
    )
    user_prompt = f"""Output language: {output_language}.
Locale code: {selected_locale}.

Write the paid Life Map Reading using exactly these 12 sections and stable section codes:
{section_lines}

Strict output format:
- Return valid JSON only.
- Do not wrap the JSON in Markdown.
- The JSON must match this schema:
{json.dumps(_output_schema(), ensure_ascii=False, indent=2)}

Customer reading requirements:
- Use a two-layer structure: Layer 1 is the universal core Life Map, Layer 2 is the response to the client's intake questions.
- Layer 1 must come first and remain structurally similar for every client, while using that person's actual chart facts.
- Build Layer 1 in this order: D1/Rashi foundation; Baseline Grid V2 Tier 1 audit; D9/D10/Bhava Chalit/BCC/Jaimini refinement where relevant; current and near-future dasha timing; integrated synthesis.
- Use Baseline Grid V2 to enrich the core without dumping raw technique: translate nakshatra depth, planet condition, dasha-lord condition, house strength, aspects, Arudha, scored yogas, topic vargas, and transit triggers into plain-language meaning.
- Use `critical_condition_flags` as a non-optional audit list: each listed condition must be interpreted at least once in the relevant section, especially combust Moon/Mercury/Venus or combust active dasha/significator planets. Mention the condition without fear language, and explain both the pressure and the refinement/gift it creates.
- Only after Layer 1 is established, use Layer 2 to answer client_intake directly in `practical_guidance` and tie the answer back into `life_map_summary`.
- Do not make the whole reading question-focused from the beginning. Intake personalizes the application after the core frame exists.
- Include a short method orientation in `how_to_read` that explains D1, D9, D10, Bhava Chalit/BCC, Jaimini, and dasha timing in plain language.
- Use KP/Bhava Chalit/BCC only as lived manifestation and dasha delivery, never as a replacement for D1.
- Use D9 for relationship/inner maturity only when relevant, and D10 for career/public role only when relevant.
- Include current Mahadasha, Antardasha, and Pratyantardasha when present, plus the next near-term period when provided by context.
- If client_intake is present, explicitly answer the client's stated questions after the core reading frame is complete.
- Do not over-personalize from private assumptions. Personalization must come from chart facts or client_intake.
- End with concrete practical guidance and a memorable summary.
- The final reading should feel like the client's first reading of a lifetime: clear hierarchy, emotionally resonant synthesis, and no generic filler.
- Practical guidance must include 3-5 concrete actions for the active timing, tied to chart logic.
- Before finalizing, run a final critique pass: compress repetition, sharpen the hierarchy, preserve what works, and upgrade any textbook-sounding paragraph into consultation-quality guidance.

Here is the immutable factual ai_context. Use it as the only astrological factual source:
{ai_context_json}

Here is optional client_intake collected before purchase. Use it as focus/context only, not as astrological fact:
{client_intake_json}
"""
    return {
        'prompt_version': PROMPT_VERSION,
        'intended_model': DEFAULT_MODEL,
        'locale': selected_locale,
        'system': SYSTEM_PROMPT,
        'user': user_prompt,
        'section_codes': [code for code, _title in SECTION_SCHEMA],
    }
