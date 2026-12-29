#!/bin/bash
# Rebuild the P02 lab on a fresh container (0 USD): system plugins, Python deps, fonts, CC0 samples, footage keepers.
# Run from the repo root of the claude/p02-lab checkout:  bash projects/p02/tools/setup_p02.sh
set -e
apt-get install -y -qq dragonfly-reverb-vst3 zynaddsubfx-vst >/dev/null 2>&1 || echo "apt: plugins not installed (music5 needs Dragonfly)"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ -x "$ROOT/.venv/bin/python" ] || python3 -m venv "$ROOT/.venv"
PY=${PY:-$ROOT/.venv/bin/python}
$PY -m pip install -q dawdreamer pyloudnorm matplotlib fonttools librosa onnxruntime soundfile scipy pillow 2>&1 | grep -v notice || true
cd "$(dirname "$0")"
$PY refetch.py fonts
F=/home/user/p02data/fonts
for spec in "Montserrat.ttf wght=600 Montserrat-SemiBold.ttf" "Montserrat.ttf wght=400 Montserrat-Regular.ttf" "Montserrat.ttf wght=300 Montserrat-Light.ttf" "CormorantGaramond.ttf wght=500 Cormorant-Medium.ttf"; do
  set -- $spec; [ -f $F/$3 ] || $PY -m fontTools.varLib.instancer $F/$1 $2 -o $F/$3 -q; done
$PY refetch.py samples
MIXKIT_PAUSE=8 $PY refetch.py footage m_49 m_99872 m_99866 m_100235 m_42039 m_64 m_28888 m_3652 m_3362 m_3474 m_3347 m_51549 m_1242 m_46896 m_51540 m_2684 m_2049 m_4446 m_40102 m_2676 m_44499 m_4300
echo "P02 setup done. Pixabay needs PIXABAY_API_KEY in the environment (owner)."
