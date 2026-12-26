# Drop probe: device check for issue 1998

A test plugin whose screen changes all the time while the sequence plays. Build it twice, with and without
`"HOST_CALLS_ON_AUDIO": 1` in `vst.json`'s `"defines"`, and compare the two on an MPC.

## Build

`tools/build_port.sh poc/dropprobe/vst.json` for each variant (Docker). Make a folder holding `probe.sh`, the release zips
(`tools/release.py`) and `builds/<armv7|aarch64>/{old,new}.so`: the old build is the one with `HOST_CALLS_ON_AUDIO`.

## On the MPC (root SSH, MPC OS 3.x; use a project you can lose)

1. Install with the zip's `install.sh` (it restarts MPC). Put MPC Drop Probe on a track.
2. `sh probe.sh old`, restart MPC, play a sequence, `sh probe.sh which` (must say OLD), then `sh probe.sh count`. Open the
   plugin page and leave to MAIN 100 times, a second or two apart. Note the total, and any drop on opening.
3. `sh probe.sh new`, restart MPC and repeat (`which` must say NEW).

Controls, on the new build (compare with the old if something looks odd):
- Q-Links on the four knobs, slow and fast: no jumping back.
- Tap the lower tile row quickly: the tapped tile stays lit, nothing reselects itself. (The upper row is a step light.)
- PUSH lights, releases and adds one to Pushes. The meters and readouts keep moving.
- A Q-Link turn recorded as automation records and plays back.

Removal, on the new build: while playing, delete and add the plugin about 30 times, then load another project a few times.
MPC must not freeze or restart.

Report the MPC model, OS version, both totals and anything that behaved differently. If the old build shows no dropouts, the
comparison says nothing: try a heavier plugin.
