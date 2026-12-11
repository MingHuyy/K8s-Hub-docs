#!/usr/bin/env bash
# Run AIOpsLab problems one at a time on lab1 (README.md). Before each problem, wait until lab1's
# disk is quiet (PSI I/O avg60 < 35 %) and the previous application namespace is gone.
# Needs: the aiopslab-runner image, AIOPSLAB = path of the AIOpsLab clone (applications at the
# pinned submodule commit, aiopslab/config.yml written), K8SHUB_EMAIL and K8SHUB_PASSWORD in the
# environment (passed through to the container, never written to a file).
#   AIOPSLAB=/c/.../AIOpsLab bash run_all.sh <problem id> ... >> results/run.log 2>&1
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
KCFG="${KUBECONFIG_LAB1:-$HOME/.kube/lab1.yaml}"

calm() {
  # AIOpsLab deletes the HotelReservation namespace after a problem but only uninstalls
  # SocialNetwork's Helm release: remove what is left so the next problem starts clean.
  kubectl --kubeconfig "$KCFG" delete ns test-hotel-reservation test-social-network \
    --ignore-not-found --wait=false >/dev/null 2>&1
  for _ in $(seq 1 120); do
    io=$(ssh -o BatchMode=yes lab1@lab1 "grep some /proc/pressure/io" | sed 's/.*avg60=\([0-9.]*\).*/\1/')
    left=$(kubectl --kubeconfig "$KCFG" get ns test-hotel-reservation test-social-network --no-headers 2>/dev/null | wc -l)
    if [ "$left" = 0 ] && awk -v v="$io" 'BEGIN { exit !(v < 35) }'; then return 0; fi
    echo "waiting: io avg60=$io, namespaces left=$left"
    sleep 30
  done
}

for pid in "$@"; do
  calm
  echo "=== $pid $(date -u +%FT%TZ)"
  MSYS_NO_PATHCONV=1 docker run --rm \
    -v "$(cygpath -w "$AIOPSLAB"):/aiopslab" \
    -v "$(cygpath -w "$HERE"):/work" \
    -v "$(cygpath -w "$KCFG"):/root/.kube/config:ro" \
    -e K8SHUB_EMAIL -e K8SHUB_PASSWORD \
    aiopslab-runner python -u /work/run_aiopslab.py "$pid"
  echo "=== $pid exit $? $(date -u +%FT%TZ)"
done
