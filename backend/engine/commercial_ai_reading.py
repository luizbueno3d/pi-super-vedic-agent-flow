"""AI generation helper for paid LogiCosmo Life Map readings.

This module is intentionally route-agnostic. It turns an existing deterministic
Life Map snapshot into generated customer-facing content, but does not check
payment state, write orders, or expose provider credentials.
"""

from __future__ import annotations

import copy
import json
import re
from typing import Any

from . import ai_provider
from .commercial_prompt import SECTION_SCHEMA, build_life_map_prompt


FALLBACK_SECTION_CODE = 'generated_reading'


def generate_commercial_life_map(
    snapshot: dict,
    locale: str | None = None,
    owner_email: str | None = None,
) -> dict:
    """Generate premium Life Map content from a deterministic snapshot.

    The returned dict keeps the same snapshot shape used by generated reading
    storage, replacing only content_json/content_markdown with provider output
    and adding non-secret model metadata.
    """
    prompt = build_life_map_prompt(snapshot, locale=locale)
    generated_text = ai_provider.generate_reading(
        prompt['system'],
        prompt['user'],
        owner_email=owner_email,
    )

    expected_section_codes = prompt.get('section_codes') or [code for code, _title in SECTION_SCHEMA]
    content_json = _parse_provider_content(generated_text, expected_section_codes=expected_section_codes)
    content_json, generated_text = _final_refinement_pass(
        prompt=prompt,
        draft_content=content_json,
        original_text=generated_text,
        expected_section_codes=expected_section_codes,
        owner_email=owner_email,
    )
    content_markdown = _markdown_from_content(content_json, generated_text)
    provider_name, model_name = _provider_metadata(owner_email)

    result = copy.deepcopy(snapshot)
    result['locale'] = prompt.get('locale') or locale or snapshot.get('locale')
    result['content_json'] = content_json
    result['content_markdown'] = content_markdown
    result['model_provider'] = provider_name
    result['model_name'] = model_name
    result['prompt_version'] = prompt.get('prompt_version')
    result['generation_passes'] = content_json.get('_generation_passes', ['draft']) if isinstance(content_json, dict) else ['draft']
    return result


def _final_refinement_pass(
    prompt: dict,
    draft_content: dict,
    original_text: str,
    expected_section_codes: list[str],
    owner_email: str | None = None,
) -> tuple[dict, str]:
    """Run the premium self-critique/refinement pass for structured JSON drafts."""
    if not isinstance(draft_content, dict) or draft_content.get('format') == 'fallback_text':
        return draft_content, original_text

    refinement_prompt = _build_refinement_prompt(prompt, draft_content)
    refined_text = ai_provider.generate_reading(
        prompt['system'],
        refinement_prompt,
        owner_email=owner_email,
    )
    refined_content = _parse_provider_content(refined_text, expected_section_codes=expected_section_codes)
    if not isinstance(refined_content, dict) or refined_content.get('format') == 'fallback_text':
        annotated = copy.deepcopy(draft_content)
        annotated.setdefault('generation_warnings', []).append({
            'code': 'refinement_fallback_rejected',
            'message': 'Final refinement pass did not return valid structured JSON, so the draft content was preserved.',
        })
        annotated['_generation_passes'] = ['draft', 'refinement_rejected']
        return annotated, original_text

    refined_content['_generation_passes'] = ['draft', 'final_refinement']
    return refined_content, refined_text


def _build_refinement_prompt(prompt: dict, draft_content: dict) -> str:
    return f"""FINAL REFINEMENT PASS

You are reviewing the draft paid Life Map Reading before delivery. Improve it without changing factual astrology.

Non-negotiables:
- Return valid JSON only, using the same 12 section codes and schema as the original task.
- Use only the original immutable ai_context already supplied in the first prompt; do not invent chart facts.
- Preserve what works: keep accurate chart gifts, stabilizers, warmth, useful positives, and correct client-specific answers.
- compress repetition: if Cancer rising, Scorpio Moon, Venus 7th, Rahu 12th, or any other theme appears repeatedly, each repeat must add a new angle or be removed.
- Sharpen hierarchy: make clear what matters most, what is secondary, and what is only a trigger/refinement.
- Upgrade textbook paragraphs into consultation-quality synthesis.
- Keep the two-layer architecture: universal core Life Map first, then client-intake application.
- Practical guidance must end with 3-5 concrete actions tied to the active timing.
- Preserve safety: no medical, legal, financial, fatalistic, or unsupported claims.

Original generation prompt for reference:
{prompt['user']}

Draft JSON to critique and refine:
{json.dumps(draft_content, ensure_ascii=False, indent=2)}
"""


def _parse_provider_content(text: str, expected_section_codes: list[str] | None = None) -> dict:
    raw_text = text or ''
    for candidate in _json_candidates(raw_text):
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return _attach_schema_warnings(parsed, expected_section_codes)
        return _attach_schema_warnings(
            {'title': 'Generated Life Map Reading', 'sections': parsed},
            expected_section_codes,
        )
    return _fallback_content(raw_text)


def _attach_schema_warnings(content: dict, expected_section_codes: list[str] | None) -> dict:
    """Annotate parsed AI JSON when expected commercial section codes are missing."""
    if not expected_section_codes:
        return content

    sections = content.get('sections')
    if not isinstance(sections, list):
        present_codes = set()
    else:
        present_codes = {
            section.get('code')
            for section in sections
            if isinstance(section, dict) and isinstance(section.get('code'), str)
        }
    missing = [code for code in expected_section_codes if code not in present_codes]
    if not missing:
        return content

    annotated = copy.deepcopy(content)
    annotated.setdefault('generation_warnings', []).append({
        'code': 'missing_section_codes',
        'message': 'AI response did not include every expected commercial Life Map section code.',
        'missing_section_codes': missing,
    })
    return annotated


def _json_candidates(text: str) -> list[str]:
    stripped = text.strip()
    candidates = []
    if stripped:
        candidates.append(stripped)

    fenced_blocks = re.findall(r'```(?:json|JSON)?\s*(.*?)```', text, flags=re.DOTALL)
    candidates.extend(block.strip() for block in fenced_blocks if block.strip())

    first_object = stripped.find('{')
    last_object = stripped.rfind('}')
    if first_object != -1 and last_object > first_object:
        candidates.append(stripped[first_object:last_object + 1])

    first_array = stripped.find('[')
    last_array = stripped.rfind(']')
    if first_array != -1 and last_array > first_array:
        candidates.append(stripped[first_array:last_array + 1])

    deduped = []
    for candidate in candidates:
        if candidate not in deduped:
            deduped.append(candidate)
    return deduped


def _fallback_content(text: str) -> dict:
    safe_text = text or ''
    return {
        'title': 'Generated Life Map Reading',
        'sections': [
            {
                'code': FALLBACK_SECTION_CODE,
                'title': 'Generated Reading',
                'paragraphs': [safe_text],
                'bullets': [],
                'summary': '',
            }
        ],
        'summary': '',
        'format': 'fallback_text',
    }


def _markdown_from_content(content: dict, original_text: str) -> str:
    if content.get('format') == 'fallback_text':
        return (original_text or '').strip() + '\n'

    lines = []
    title = content.get('title')
    if isinstance(title, str) and title.strip():
        lines.extend([f"# {title.strip()}", ''])

    sections = content.get('sections')
    if isinstance(sections, list):
        for section in sections:
            if not isinstance(section, dict):
                lines.extend([str(section), ''])
                continue

            section_title = section.get('title') or section.get('code')
            if isinstance(section_title, str) and section_title.strip():
                lines.append(f"## {section_title.strip()}")

            _append_paragraphs(lines, section.get('paragraphs'))
            _append_bullets(lines, section.get('bullets'))

            summary = section.get('summary')
            if isinstance(summary, str) and summary.strip():
                lines.extend([summary.strip(), ''])
            elif lines and lines[-1] != '':
                lines.append('')

    summary = content.get('summary')
    if isinstance(summary, str) and summary.strip():
        if lines and lines[-1] != '':
            lines.append('')
        lines.extend(['## Summary', summary.strip(), ''])

    if lines:
        return '\n'.join(lines).strip() + '\n'
    return json.dumps(content, ensure_ascii=False, indent=2) + '\n'


def _append_paragraphs(lines: list[str], paragraphs: Any) -> None:
    if isinstance(paragraphs, str):
        if paragraphs.strip():
            lines.extend([paragraphs.strip(), ''])
        return
    if not isinstance(paragraphs, list):
        return
    for paragraph in paragraphs:
        if isinstance(paragraph, str) and paragraph.strip():
            lines.extend([paragraph.strip(), ''])


def _append_bullets(lines: list[str], bullets: Any) -> None:
    if not isinstance(bullets, list):
        return
    for bullet in bullets:
        if isinstance(bullet, str) and bullet.strip():
            lines.append(f"- {bullet.strip()}")
    if bullets:
        lines.append('')


def _provider_metadata(owner_email: str | None) -> tuple[str, str]:
    provider = ai_provider.get_active_provider(owner_email)
    if not provider:
        return 'unknown', 'unconfigured'
    return (
        str(getattr(provider, 'name', None) or 'unknown'),
        str(getattr(provider, 'model', None) or 'unconfigured'),
    )
