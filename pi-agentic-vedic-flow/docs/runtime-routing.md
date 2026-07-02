# Runtime Routing

## Goal

Load only the skills that matter for the actual chart question.

## Routing inputs

- user question
- chart summary
- active dasha information
- relevant divisional charts
- current transit context when needed

## Routing flow

1. classify question type
   - broad natal reading
   - relationship
   - career
   - timing
   - remedies
   - compatibility

2. identify chart primitives involved
   - planets
   - houses
   - lords
   - nakshatras
   - dashas
   - yogas
   - vargas

3. fetch only matching skill families

4. rank retrieved skills by:
   - source quality
   - specificity to the question
   - alignment with the actual chart factors
   - confidence score

5. synthesize with chart facts

## Example

Question: `What does my Saturn mahadasha mean for marriage?`

Likely skill groups:
- Saturn core skill
- 7th house skill
- 7th lord skill
- Saturn dasha skill
- D9/Navamsha relationship skill
- marriage domain synthesis skill

## Hard rule

The router should explain why each skill was loaded.
If it cannot explain that, it is probably loading too much junk.
