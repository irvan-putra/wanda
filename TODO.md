# TODO

A plan, not research. Dates are guesses and any phase can be dropped if an earlier one
fails. Copied from the roadmap on the Dreamport notes page
(https://vanipy.com/kaji/dreamport/).

## Where it stands

Early idea. Nothing here is a product. The first goal is only to find out whether one
avatar format can survive a trip through a few different apps. The first small tools are in
`scripts/`.

## Phase 0: now to 17 Dec 2026, watch and read

- [ ] Read Dreamport's launch terms when they appear: what it allows, what it charges,
      what the license says about converted content.
- [ ] Decide whether this is a hobby project, a community project or a company.

Tracked as issue #1.

## Phase 1: about 1 to 2 months, prove the format

- [ ] Take one avatar in VRM or glTF and load it in two or three apps.
- [ ] Log what breaks (rigs, shaders, expressions, licenses) with `scripts/compat_log.py`.
- [ ] Unknown: is one format enough to be worth it? If not, narrow the scope.

Tracked as issue #2.

## Phase 2: about 2 to 4 months, a demo world

- [ ] Self-host an Overte server (roughly Rp90,000 a month) and make one small world.
- [ ] Invite a few Comifuro circles and one or two game developers to put something in it.
- [ ] Unknown: does anyone come back a second time?

Tracked as issue #3.

## Phase 3: in parallel from phase 1, people and legal

- [ ] Open one community channel. Ask for invitations into existing groups, do not recruit.
- [ ] Meet a copyright lawyer: what can a fan-integration project do under Law No. 28 of 2014?
- [ ] Follow Stop Killing Games-style campaigns and the EU Commission's code-of-conduct talks.

Tracked as issue #4.

## Phase 4: about 6 months, a v0.1

- [ ] One portable avatar working in the demo world and in two outside apps via converters.
- [ ] A public list of what is converted and under which permission.
- [ ] A plain rule: free and non-commercial until a license and a legal pool exist.
- [ ] An open spec, written down, so others can build the same thing.

Tracked as issue #5.

## What would change the plan

Dreamport opening its format, a game maker offering a license, a legal threat, or no
community interest after phase 2. Any of these is a reason to stop or change direction.

## Script ideas

- [ ] `convert_avatar.py`: VRM 0.x to VRM 1.0 metadata mapping, as an experiment.
- [ ] Texture and polygon budget report per target app.
- [ ] Expression (blendshape) name mapping between formats.

Tracked as issue #6.
