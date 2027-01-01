"""Official public helplines. This is the only app file that may contain phone numbers.

The source and the date of the check are next to each number. Nobody has test-called these numbers.
"""

from datetime import date

from app.schemas import Contact, IncidentType

LAST_CHECKED = date(2026, 12, 23)

ERSS = "https://112.gov.in/"  # the site of the emergency system itself
TELE_MANAS = "https://telemanas.mohfw.gov.in/home"  # Ministry of Health
INDIA_GOV = "https://india.gov.in/directory/helpline"
NCW = "https://www.ncw.gov.in/other-useful-helplines/"
PIB_HIGHWAY = "https://pib.gov.in/PressReleasePage.aspx?PRID=2310140"
NALSA = "https://nalsa.gov.in/promoting-inclusive-legal-system/"
NHM = "https://nhm.gov.in/index1.php?lang=1&level=2&sublinkid=1217&lid=189"
PIB_LPG = "https://pib.gov.in/PressReleasePage.aspx?PRID=2197009"


def _contact(number: str, name: str, use_for: str, source: str, checked: date = LAST_CHECKED) -> Contact:
    return Contact(name=name, number=number, use_for=use_for, source=source, last_checked=checked)


EMERGENCY = _contact("112", "Emergency", "Police, fire, medical", ERSS, date(2027, 1, 1))
# The National Health Mission: 108 is for critical care and accidents, 102 mainly for patient transport, and "35 States/UTs
# have the facility where people can Dial 108 or 102". It does not say that every state has both.
EMERGENCY_AMBULANCE = _contact(
    "108", "Emergency ambulance", "Accidents and serious illness. It may not work in every state", NHM, date(2027, 1, 1)
)
AMBULANCE = _contact("102", "National Ambulance Service", "Ambulance", INDIA_GOV)
WOMEN = _contact("181", "Women's helpline", "Help for women", NCW)
NCW_WOMEN = _contact("14490", "NCW women's helpline", "Help for women, 24x7", NCW)
CHILD = _contact("1098", "Child helpline", "Help for children", NCW, date(2027, 1, 1))
CYBER_FRAUD = _contact("1930", "Cyber fraud helpline", "Cyber fraud", NCW)
HIGHWAY = _contact(
    "1033", "National highway helpline", "National highway emergencies", PIB_HIGHWAY
)
MENTAL_HEALTH = _contact("14416", "Tele-MANAS", "Mental health", TELE_MANAS, date(2027, 1, 1))
LEGAL_AID = _contact("15100", "NALSA legal aid", "Free legal aid", NALSA)
GAS_LEAK = _contact("1906", "LPG leak helpline", "LPG gas leaks", PIB_LPG)

ALL_CONTACTS: list[Contact] = [
    EMERGENCY,
    EMERGENCY_AMBULANCE,
    AMBULANCE,
    WOMEN,
    NCW_WOMEN,
    CHILD,
    CYBER_FRAUD,
    HIGHWAY,
    MENTAL_HEALTH,
    LEGAL_AID,
    GAS_LEAK,
]

# The order is the order shown to the user. Critical cases always start with EMERGENCY.
BY_INCIDENT: dict[IncidentType, list[Contact]] = {
    "road_accident": [EMERGENCY, EMERGENCY_AMBULANCE, AMBULANCE, HIGHWAY],
    "medical_emergency": [EMERGENCY, EMERGENCY_AMBULANCE, AMBULANCE],
    "violence": [EMERGENCY, WOMEN, CHILD, LEGAL_AID],
    "domestic_violence": [EMERGENCY, WOMEN, NCW_WOMEN, CHILD, LEGAL_AID],
    "cyber_fraud": [CYBER_FRAUD, EMERGENCY],
    "unknown": [EMERGENCY],
}
SELF_HARM: list[Contact] = [EMERGENCY, MENTAL_HEALTH]
CHILD_ABUSE: list[Contact] = [EMERGENCY, CHILD]
# For the "unknown" reply when no danger was found.
UNKNOWN: list[Contact] = [EMERGENCY, MENTAL_HEALTH]
EMOTIONAL_SUPPORT: list[Contact] = [MENTAL_HEALTH, EMERGENCY]
# Call from outside, see the "gas_leak" guide.
GAS: list[Contact] = [EMERGENCY, GAS_LEAK]
