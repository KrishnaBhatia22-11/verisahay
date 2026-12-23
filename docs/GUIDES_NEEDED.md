# Guides that are still needed

Checked again at the end of Phase 2: no guide was written or reviewed. `python -m scripts.check_sources` lists every
guide and contact without a review. After a real review, add the name, source and date to `GUIDE_REVIEWS` in
`app/sources.py`.

The app finds these dangers, but it has no guide for them. For now they get the existing 112 reply.
No new medical or safety steps were written.

Each guide needs an official source and a review by an expert before it is used.

| Danger | Name in `danger_signs` | Reply shown now | Reviewer needed |
| --- | --- | --- | --- |
| Gas leak | `gas leak` | Call 112, the `unknown` steps | Fire service or gas safety expert |
| Fallen or live electric wire | `fallen electric wire` | Call 112, the `unknown` steps | Electricity company or fire service |
| Childbirth | `childbirth` | Call 112, the medical steps | Doctor or midwife |
| Severe allergy | `severe allergy` | Call 112, the medical steps | Doctor |
| Swallowed object, such as a battery | `swallowed object` | Call 112, the medical steps | Doctor |
| Trapped or crushed | `trapped or crushed` | Call 112, the medical steps | Doctor and rescue service |
| Head injury | `head injury` | Call 112, the medical steps | Doctor |
| Serious burn | `serious burn` | Call 112, the medical steps | Doctor |
| Body part cut off or caught in a machine | `amputation or crush` | Call 112, the medical steps | Doctor |
| Shock or collapse | `shock or collapse` | Call 112, the medical steps | Doctor |
| Very ill baby | `very ill baby` | Call 112, the medical steps | Doctor for children |
| Very low blood sugar | `low blood sugar` | Call 112, the medical steps | Doctor |
| Being followed | `being followed` | The violence steps | Police |
| Someone breaking in | `break-in` | The violence steps | Police |

Also found in the second review. The app has no fitting reply, so these get the "unknown" or a general reply:

| Situation | Reply shown now | Reviewer needed |
| --- | --- | --- |
| Someone asks a child for photos, or threatens to post private photos | `unknown` or the violence steps | Child protection, police, lawyer |
| Trapped in a lift or in a car with an unsafe driver | `unknown` | Police or rescue service |
| Flood and earthquake | `unknown` | Disaster management authority |
| Animal bite | `unknown` | Doctor |

The medical steps are not reviewed either. See `docs/REPLIES_REVIEW.md` for all fixed replies.
