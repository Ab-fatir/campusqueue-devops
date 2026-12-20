set -eu
if test -e results/cluster-started; then
  helm uninstall cq-monitor --ignore-not-found --kube-context tallat029 -n cq029 || true
  minikube delete -p tallat029
fi
if test -n "${TAG:-}"; then
  docker compose down -v
  docker image rm "$PREFIX-web:$TAG-v2" || true
  for s in web queueapi store; do
    docker image rm "$PREFIX-$s:$TAG" "cq-$s-ci:$TAG" || true
  done
fi
