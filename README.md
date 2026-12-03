# wanda

wanda is a codename for an open, federated way to carry one avatar and identity across many
worlds and apps, without one company holding the keys.

The name comes from wayang kulit purwa. A *wanda* is one character's particular look for a
mood or moment: the same Arjuna, carved and painted differently for wooing or for combat.
One character, many forms.

## Why

Somnium Space announced Dreamport, which lets you carry your avatar into other PC VR games,
but it is a proprietary, single-company hub. The open side has open worlds (Overte) and
federated chat, and nothing that carries identity across third-party apps. The research,
sources and reasoning are in the public notes:
https://vanipy.com/kaji/dreamport/

## Status

Early idea. Nothing here is a product. The first goal is only to find out whether one
avatar format can survive a trip through a few different apps. See `TODO.md` for the plan
and `scripts/` for the first small tools.

## Scripts

Plain Python 3, standard library only.

- `scripts/inspect_avatar.py` prints what a `.glb` or `.vrm` file contains.
- `scripts/check_humanoid.py` checks a VRM file against the VRM 1.0 required bone list.
- `scripts/compat_log.py` keeps a simple log of what worked or broke in each app.

Run the tests with `python3 -m unittest discover tests`.

## Rules of this project

- Free and non-commercial until a license and a legal fund exist.
- Say what is converted and under which permission. Respect each avatar's license.
- No personal data in the repo.

License: MIT, see `LICENSE`.

Built with AI assistance. Not everything by Irvan.
