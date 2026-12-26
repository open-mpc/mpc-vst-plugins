#!/bin/sh
# Run on the MPC as root:  sh probe.sh old|new|which|count
# old/new swap the installed test plugin's .so (restart the MPC afterwards). which says what MPC has loaded.
# count prints a line for every audio dropout until you press Ctrl-C.
HERE=$(cd "$(dirname "$0")" && pwd)
# the installer picks the folder ("VST2 Plugins" on a drive, or Synths), so look for it
find_dir() {
  for f in ${ROOTS:-/sdcard /nvme /media}; do
    find "$f" -maxdepth 6 -name dropprobe.so -path '*VST - MPC Drop Probe/dropprobe.so' 2>/dev/null
  done | grep -v '/portable/' | head -n 1
}
F=${PLUG_DIR:+$PLUG_DIR/dropprobe.so}
ST=${STATUS:-/proc/asound/card0/pcm0p/sub0/status}
case "$1" in
  old|new)
    case "$(uname -m)" in aarch64) A=aarch64 ;; *) A=armv7 ;; esac
    [ -n "$F" ] || F=$(find_dir)
    DIR=$(dirname "$F")
    [ -f "$DIR/dropprobe.so" ] || { echo "test plugin not found (install it first, or set PLUG_DIR to its folder)"; exit 1; }
    cp "$HERE/builds/$A/$1.so" "$DIR/dropprobe.so.new" && mv "$DIR/dropprobe.so.new" "$DIR/dropprobe.so" || exit 1
    echo "installed the $1 build ($A) in $DIR. Restart the MPC now." ;;
  which)
    P=$(pidof MPC) || { echo "MPC is not running"; exit 1; }
    grep -q "dropprobe.so" /proc/${P%% *}/maps 2>/dev/null || { echo "load MPC Drop Probe on a track first"; exit 1; }
    if cat /proc/${P%% *}/task/*/comm 2>/dev/null | grep -q '^vst-host'; then echo "vst-host thread present: NEW build (if no other new-wrapper plugin is loaded)"
    else echo "no vst-host thread: OLD build"; fi ;;
  count)
    t0() { awk '/trigger_time/{print $2}' "$ST" 2>/dev/null; }
    last=$(t0); n=0
    [ -n "$last" ] || { echo "audio is not running ($ST)"; exit 1; }
    echo "counting; press Ctrl-C to stop"
    while sleep 0.2; do
      t=$(t0)
      [ -n "$t" ] && [ "$t" != "$last" ] && { n=$((n+1)); echo "dropout $n  $(date +%T)"; last=$t; }
    done ;;
  *) echo "usage: sh probe.sh old|new|which|count"; exit 1 ;;
esac
