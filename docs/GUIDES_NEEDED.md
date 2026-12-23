# Guides that are still needed

Updated on 23 December 2026. 14 first aid guides were added from [GUIDE_SOURCES.md](GUIDE_SOURCES.md): choking, choking baby,
burn, seizure, poisoning, snakebite, electric shock (also a fallen wire), gas leak, drowning, heart attack, stroke, severe
allergy, head injury and low sugar. They are written from published sources and not reviewed by a doctor or lawyer.

A new guide needs a source for every step, or the mark "own caution", in `app/sources.py`. `python -m scripts.check_sources`
lists what is old or incomplete.

## Waiting for a decision

| Situation | Reply shown now | Open point |
| --- | --- | --- |
| Animal bite | `unknown` | Wash for 10 or 15 minutes? See [SOURCE_REPORT.md](SOURCE_REPORT.md) |

## Found by the app, but without a guide

| Danger | Name in `danger_signs` | Reply shown now |
| --- | --- | --- |
| Childbirth | `childbirth` | Call 112, the medical steps |
| Swallowed object, such as a battery | `swallowed object` | Call 112, the medical steps |
| Trapped or crushed | `trapped or crushed` | Call 112, the medical steps |
| Serious injury, such as a visible bone | `serious injury` | Call 112, the medical steps |
| Body part cut off or caught in a machine | `amputation or crush` | Call 112, the medical steps |
| Shock or collapse | `shock or collapse` | Call 112, the medical steps |
| Very ill baby | `very ill baby` | Call 112, the medical steps |
| Being followed | `being followed` | The violence steps |
| Someone breaking in | `break-in` | The violence steps |

## Situations without a fitting reply

| Situation | Reply shown now |
| --- | --- |
| Someone asks a child for photos, or threatens to post private photos | `unknown` or the violence steps |
| Trapped in a lift or in a car with an unsafe driver | `unknown` |
| Flood and earthquake | `unknown` |

All fixed replies in three languages: [REPLIES_REVIEW.md](REPLIES_REVIEW.md).
