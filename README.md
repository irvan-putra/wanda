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

See [`TODO.md`](TODO.md) for the plan and where it stands: each phase points at its issue.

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

License: AGPL-3.0, see `LICENSE`.

## Roadmap

One line per open item, and the line points at the issue that carries it.

- [#1 Phase 0: watch and read, now to 17 Dec 2026](https://github.com/irvan-putra/wanda/issues/1)
- [#2 Phase 1: prove the format, about 1 to 2 months](https://github.com/irvan-putra/wanda/issues/2)
- [#3 Phase 2: a demo world, about 2 to 4 months](https://github.com/irvan-putra/wanda/issues/3)
- [#4 Phase 3: people and legal, in parallel from phase 1](https://github.com/irvan-putra/wanda/issues/4)
- [#5 Phase 4: a v0.1, about 6 months](https://github.com/irvan-putra/wanda/issues/5)
- [#6 Script ideas](https://github.com/irvan-putra/wanda/issues/6)
- [#7 Mutation testing: mutmut, the gate and the first measurement](https://github.com/irvan-putra/wanda/issues/7)

Built with AI assistance. Not everything by Irvan.
