# Guides that are still needed

Updated on 24 December 2026. 15 first aid guides were added from [GUIDE_SOURCES.md](GUIDE_SOURCES.md): choking, choking baby,
burn, seizure, poisoning, snakebite, electric shock (also a fallen wire), gas leak, drowning, heart attack, stroke, severe
allergy, head injury, low sugar and animal bite. They are written from published sources and not reviewed by a doctor or lawyer.

Eight more were approved by Krishna on 24 December 2026: chemical burn, chemical in the eye, heatstroke, nosebleed, asthma attack,
severed part, ill baby and swallowed object.

A new guide needs a source for every step, or the mark "own caution", in `app/sources.py`. `python -m scripts.check_sources`
lists what is old or incomplete.

## Found by the app, but without a guide

| Danger | Name in `danger_signs` | Reply shown now |
| --- | --- | --- |
| Childbirth | `childbirth` | Call 112, the medical steps |
| Trapped or crushed | `trapped or crushed` | Call 112, the medical steps |
| Serious injury, such as a visible bone | `serious injury` | Call 112, the medical steps |
| Body part caught in a machine, not cut off | `amputation or crush` | Call 112, the medical steps |
| Shock or collapse, not from heat | `shock or collapse` | Call 112, the medical steps |
| Being followed | `being followed` | The violence steps |
| Someone breaking in | `break-in` | The violence steps |

One draft waits for a better source: childbirth, see [GUIDE_DRAFTS.md](GUIDE_DRAFTS.md).

## Open questions, nothing changed for now

- Saving the transaction ID and screenshots after a fraud has no source yet. It is marked as own caution.
- Disasters, such as a flood or an earthquake, get the general or the fire reply. A guide needs a source.
- High blood sugar has no guide. The app only avoids the guide that gives sugar.
- A man who is beaten by his wife sees 181, the women's helpline. No official number for men was found.
- After lightning, no line says that it is safe to touch the person. No page that was read says it.
- A deaf user, or one who cannot speak on the phone, is only told to call 112. A way without a voice call needs a source.

## Situations without a fitting reply

| Situation | Reply shown now |
| --- | --- |
| Someone asks a child for photos, or threatens to post private photos | `unknown` or the violence steps |
| Trapped in a lift or in a car with an unsafe driver | `unknown` |
| Flood and earthquake | `unknown` |

All fixed replies in three languages: [REPLIES_REVIEW.md](REPLIES_REVIEW.md).
