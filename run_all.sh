#!/usr/bin/env bash
set -eo pipefail
SRC=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
NEV=${1:-100000}
if [[ $# -gt 1 || ! $NEV =~ ^[1-9][0-9]*$ ]]; then
  echo "Использование: bash run_all.sh [положительное число событий на энергию]" >&2
  exit 2
fi
source "$SRC/setup_env.sh"
python3 -c 'import numpy, matplotlib' || {
  echo "Для отчёта нужны Python 3, numpy и matplotlib (см. README.md)." >&2
  exit 1
}
bash "$SRC/build.sh"
source "$BUILD/runtime-env.sh"
cd "$BUILD"
sed -i "s|^/control/alias nev .*|/control/alias nev $NEV|" spectra.mac
echo "Спектры 661 и 1461 кэВ: по $NEV событий..."
if ! ./gamma_spectra spectra.mac > spectra.log 2>&1; then
  tail -n 40 spectra.log >&2
  exit 1
fi
python3 "$SRC/analysis/analyze.py" --data "$BUILD/out" --res "$SRC/results" --expected "$NEV"
echo "Полный журнал: $BUILD/spectra.log"
