# Skill Schema

Each production skill should eventually follow a consistent structure.

## Draft schema

```yaml
id: jupiter-in-7th-house
status: draft | reviewed | production
category: planet-house
sources:
  - type: classical
    title: ...
    citation: ...
  - type: modern
    title: ...
    citation: ...
chart_dependencies:
  - planet_position
  - house_position
  - dignity
  - aspects
  - navamsha_condition
  - dasha_activation
confidence_policy:
  base: medium
  increase_when:
    - repeated across sources
    - supported by chart condition stack
  decrease_when:
    - contradictory sources
    - weak dignity context
runtime_checks:
  - check_sign_dignity
  - check_house_lordship
  - check_benefic_malefic_influences
  - check_divisional_support
  - check_dasha_activation
avoid_overclaiming:
  - do_not_predict_single_outcome
  - do_not_ignore_modifiers
```

## Body sections

1. summary
2. interpretation checklist
3. modifiers
4. contradiction notes
5. examples of safe conclusions
6. examples of unsafe conclusions
7. remedy notes if applicable

## Design rule

A good skill helps the runtime think carefully.
A bad skill hands the runtime a lazy canned answer.
