#!/usr/bin/env bash
set -eo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/setup_env.sh"
bash "$SRC/build.sh"
source "$BUILD/runtime-env.sh"
cd "$BUILD"
exec ./gamma_spectra "$@"
