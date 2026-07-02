"""
Vedic Astrology Knowledge Base

Correct facts about planetary dignities, relationships, and positions.
This file serves as a reference for the AI agents to ensure accuracy.
"""

# Planetary Sign Rulerships
SIGN_RULERS = {
    "Aries": "Mars",
    "Taurus": "Venus",
    "Gemini": "Mercury",
    "Cancer": "Moon",
    "Leo": "Sun",
    "Virgo": "Mercury",
    "Libra": "Venus",
    "Scorpio": "Mars",
    "Sagittarius": "Jupiter",
    "Capricorn": "Saturn",
    "Aquarius": "Saturn",
    "Pisces": "Jupiter",
}

# Planet Sign Dignities (Exaltation, Own Sign, Moolatrikona, Debilitation)
PLANET_DIGNITIES = {
    "Sun": {
        "exaltation": "Aries",
        "own_signs": ["Leo"],
        "moolatrikona": "Leo 0-20°",
        "debilitation": "Libra",
        "friends": ["Moon", "Mars", "Jupiter"],
        "enemies": ["Venus", "Saturn"],
        "neutral": ["Mercury"],
    },
    "Moon": {
        "exaltation": "Taurus",
        "own_signs": ["Cancer"],
        "moolatrikona": "Cancer 0-3°",
        "debilitation": "Scorpio",
        "friends": ["Sun", "Mercury"],
        "enemies": [],
        "neutral": ["Mars", "Jupiter", "Venus", "Saturn"],
    },
    "Mars": {
        "exaltation": "Capricorn",
        "own_signs": ["Aries", "Scorpio"],
        "moolatrikona": "Aries 0-12°",
        "debilitation": "Cancer",
        "friends": ["Sun", "Moon", "Jupiter"],
        "enemies": ["Mercury"],
        "neutral": ["Venus", "Saturn"],
    },
    "Mercury": {
        "exaltation": "Virgo",
        "own_signs": ["Gemini", "Virgo"],
        "moolatrikona": "Virgo 0-15° or 16-20°",
        "debilitation": "Pisces",
        "friends": ["Sun", "Venus"],
        "enemies": ["Moon"],
        "neutral": ["Mars", "Jupiter", "Saturn"],
    },
    "Jupiter": {
        "exaltation": "Cancer",
        "own_signs": ["Sagittarius", "Pisces"],
        "moolatrikona": "Sagittarius 0-10°",
        "debilitation": "Capricorn",  # NOT Libra!
        "friends": ["Sun", "Moon", "Mars"],
        "enemies": ["Mercury", "Venus"],
        "neutral": ["Saturn"],
    },
    "Venus": {
        "exaltation": "Pisces",
        "own_signs": ["Taurus", "Libra"],
        "moolatrikona": "Libra 0-15°",
        "debilitation": "Virgo",
        "friends": ["Mercury", "Saturn"],
        "enemies": ["Sun", "Moon"],
        "neutral": ["Mars", "Jupiter"],
    },
    "Saturn": {
        "exaltation": "Libra",
        "own_signs": ["Capricorn", "Aquarius"],
        "moolatrikona": "Aquarius 0-20°",
        "debilitation": "Aries",
        "friends": ["Mercury", "Venus"],
        "enemies": ["Sun", "Moon", "Mars"],
        "neutral": ["Jupiter"],
    },
    "Rahu": {
        "exaltation": None,
        "own_signs": [],
        "moolatrikona": None,
        "debilitation": None,
        "friends": ["Saturn", "Mercury", "Venus"],
        "enemies": ["Sun", "Moon", "Mars"],
        "neutral": ["Jupiter"],
    },
    "Ketu": {
        "exaltation": None,
        "own_signs": [],
        "moolatrikona": None,
        "debilitation": None,
        "friends": ["Mars", "Jupiter"],
        "enemies": ["Sun", "Moon", "Venus"],
        "neutral": ["Saturn", "Mercury"],
    },
}


def get_planet_dignity(planet: str, sign: str) -> str:
    """Get the dignity of a planet in a given sign."""
    if planet not in PLANET_DIGNITIES:
        return "unknown"
    
    info = PLANET_DIGNITIES[planet]
    
    if sign == info.get("exaltation"):
        return "exalted"
    elif sign in info.get("own_signs", []):
        return "own sign"
    elif planet in ["Sun", "Moon", "Mars", "Jupiter", "Saturn"] and sign in info.get("friends", []):
        return "friendly"
    elif planet in ["Sun", "Moon", "Mars", "Jupiter", "Saturn"] and sign in info.get("enemies", []):
        return "enemy"
    elif planet in ["Sun", "Moon", "Mars", "Jupiter", "Saturn"] and sign in info.get("neutral", []):
        return "neutral"
    elif planet in ["Mercury", "Venus"] and sign in info.get("friends", []):
        return "friendly"
    elif planet in ["Mercury", "Venus"] and sign in info.get("enemies", []):
        return "enemy"
    elif planet in ["Mercury", "Venus"] and sign in info.get("neutral", []):
        return "neutral"
    
    return "neutral"


def get_sign_ruler(sign: str) -> str:
    """Get the ruling planet of a sign."""
    return SIGN_RULERS.get(sign, "unknown")


# Nakshatra Padas
NAKSHATRAS = [
    {"name": "Ashwini", "lord": "Ketu", "sign": "Aries", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Bharani", "lord": "Venus", "sign": "Aries", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Krittika", "lord": "Sun", "sign": "Aries/Taurus", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Rohini", "lord": "Moon", "sign": "Taurus", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Mrigashira", "lord": "Mars", "sign": "Taurus/Gemini", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Ardra", "lord": "Rahu", "sign": "Gemini", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Punarvasu", "lord": "Jupiter", "sign": "Gemini/Cancer", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Pushya", "lord": "Saturn", "sign": "Cancer", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Ashlesha", "lord": "Mercury", "sign": "Cancer", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Magha", "lord": "Ketu", "sign": "Leo", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Purva Phalguni", "lord": "Venus", "sign": "Leo", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Uttara Phalguni", "lord": "Sun", "sign": "Leo/Virgo", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Hasta", "lord": "Moon", "sign": "Virgo", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Chitra", "lord": "Mars", "sign": "Virgo/Libra", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Swati", "lord": "Rahu", "sign": "Libra", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Vishakha", "lord": "Jupiter", "sign": "Libra/Scorpio", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Anuradha", "lord": "Saturn", "sign": "Scorpio", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Jyeshtha", "lord": "Mercury", "sign": "Scorpio", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Mula", "lord": "Ketu", "sign": "Sagittarius", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Purva Ashadha", "lord": "Venus", "sign": "Sagittarius", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Uttara Ashadha", "lord": "Sun", "sign": "Sagittarius/Capricorn", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Shravana", "lord": "Moon", "sign": "Capricorn", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Dhanishta", "lord": "Mars", "sign": "Capricorn/Aquarius", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Shatabhisha", "lord": "Rahu", "sign": "Aquarius", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
    {"name": "Purva Bhadrapada", "lord": "Jupiter", "sign": "Aquarius/Pisces", "padas": ["Aries", "Taurus", "Gemini", "Cancer"]},
    {"name": "Uttara Bhadrapada", "lord": "Saturn", "sign": "Pisces", "padas": ["Leo", "Virgo", "Libra", "Scorpio"]},
    {"name": "Revati", "lord": "Mercury", "sign": "Pisces", "padas": ["Sagittarius", "Capricorn", "Aquarius", "Pisces"]},
]
