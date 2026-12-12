# Free closed-source plugins in Plugin Manager (design, proposed 2026-12-12)

A design for the opt-in in `POLICY.md` ("Free closed-source plugins in Plugin Manager"). Nothing here is built yet, and nothing
should be until that section is adopted. Asked for in issue #1476 (now discussion #1548).

## What it does
Free plugins whose source is private can be installed and updated through Plugin Manager, but only by people who turn it on in
Settings and accept a warning. Everyone else, and every client already in use, sees exactly what they see today.

## What already exists (read 2026-12-12, offline)
- **SDK zips get our own installer.** `tools/catalog_build.py` (`sdk_converted_assets`) turns a release whose only package is an
  Akai SDK zip (`*-mpc-sdk.zip`) into catalog-format zips with the canonical `install.sh` (`tools/sdk_release.py`), hosted once on
  the `sdk-converted` release of this repo. A closed-source developer never ships an install script.
- **Binary checks that need no source.** `tools/catalog_check.py` checks the ELF type (armv7 / aarch64), the newest glibc it needs,
  and the calls it imports (`RISKY_CALLS`: network, running programs, changing the system).
- **A model for the setting.** Plugin Manager (`open-mpc/plugin-manager`, `src/manager.c`) has "Beta plugins SHOWN / HIDDEN" in
  Settings: `show_beta`, saved as `beta=` in `<base>/.openmpcpm-settings`, applied in `hidden_here()`, which the screen and the
  web page share.
- **A model for the warning.** The restart prompt (`confirm`) takes every tap until it is answered.
- **A filter dropdown.** The header's kind filter (`kindf`: ALL, INSTRUMENTS, EFFECTS, ADDINS; `menu_open == 1`).

## Catalog (this repo)
- Entries go in `catalog/closed/<id>.json`: the fields of a `catalog/plugins/` entry, with `"source": "closed"` and a licence of
  `LicenseRef-Freeware` (or the developer's own `LicenseRef-...`). `repo` is the public GitHub repo whose releases carry the SDK zip.
- `check_entry` gets a closed variant: no SPDX/`source_available` rule, `kind` is `instrument` or `effect`, `min_os` is `3.10.1`,
  and the release must be an SDK zip (a release with an `install.sh` of its own is refused).
- The build writes them to **`catalog-closed.json`** (same shape as `catalog.json`, `"source": "closed"` on every entry) and never
  to `catalog.json`. A test checks that no closed entry reaches `catalog.json`, and `tools/compat/run.sh` keeps passing unchanged.
- The risky calls found in the binary are written to the entry (`"flags": [...]`) for the card to show, not for review.
- Checksums, versions, yanking (`catalog/yanked.json`) and the automatic validation issue work as for any entry.
- The current link-only listings of free closed plugins (`catalog/listings/`) stay where they are. A developer who wants
  installs opens a `catalog/closed/` PR and the listing is removed in the same PR.

## Plugin Manager (`open-mpc/plugin-manager`)
- **Setting.** `show_closed`, saved as `closed=0|1` in `.openmpcpm-settings`, default 0. Settings row: "Closed-source plugins
  HIDDEN / SHOWN" (`set_closed_btn`, `set_closed_txt`), next to the beta row.
- **Warning.** Going from off to on opens a prompt that takes every tap until answered (like `confirm`); CANCEL leaves it off.
  Shown every time it is turned on. Wording:

  > **Closed-source plugins**
  > The code of these plugins is private: nobody outside the developer can read or rebuild it. OpenMPC checks the file's
  > checksum, what it asks the system for and its branding, but not what it does. A plugin runs inside MPC with full access
  > to the device and your projects. Only install plugins from developers you trust.
  > [ TURN ON ]  [ CANCEL ]

- **Feed.** With the setting on, the catalog fetch also reads `catalog-closed.json` (beside `CATALOG_URL`, with the same
  fallback) and marks those packages `closed`. With it off the file is not fetched, but an installed closed plugin is still
  recognised: its `mpc-plugin.json` says `"source": "closed"`, so it shows as installed and can be removed. Updates for it are
  offered only with the setting on.
- **Hiding.** `hidden_here()` hides a closed package when `show_closed` is off, when `vst2 != 2` (older MPC OS, or External Plugin
  Support off), and never hides one that is installed.
- **Filter.** A second header dropdown next to the kind filter: **OPEN / CLOSED / ALL** (`srcf`), shown only while the setting
  is on; with it off everything listed is open source anyway. Default ALL.
- **Card.** A "Closed source" badge (like the beta badge); the detail page repeats one line of the warning and lists the
  binary's flags (network, runs programs, changes the system) when it has any.
- **Install.** Unchanged: the converted zip, its checksum, our `install.sh`, into `VST2 Plugins` (`vst2_target`).
- **Web page.** `web.c` uses `hidden_here()`, so it follows the setting; it shows the badge and the filter too.

## Website (`tools/catalog_site.py`)
- Closed entries are shown in the main catalog, not under "Other sources" (that tab stays for paid, link-only listings).
- A source filter (Open, Closed, All), default Open, next to the existing kind filter. Choosing Closed or All first shows the
  same warning once per browser.
- The card shows the "Closed source" badge and its flags; the install instructions say they need Plugin Manager with the
  setting on, MPC OS 3.10.1 and External Plugin Support.

## Not in scope at first
Paid plugins and licence keys; the desktop app and the USB stick (they read `catalog.json` only); addins, patches and
alternative OSes; MPC OS before 3.10.1.

## Work, in order (once the policy is adopted)
1. Catalog: `catalog/closed/`, the closed `check_entry`, `catalog-closed.json`, tests (including "never in `catalog.json`").
2. Website: badge, source filter, warning.
3. Plugin Manager: setting, warning prompt, feed, `hidden_here()`, filter, badge; tests in `tests/drive.c` like the beta toggle.
4. `CATALOG.md` and `CATALOG_REVIEW.md`: how to submit and what a reviewer checks (branding, and that the entry qualifies).
5. A device check on 3.10.1 (an MPC and a Force): turn on, warning, install, update, turn off, remove.
