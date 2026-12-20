set -euo pipefail
k() { kubectl --context tallat029 -n cq029 "$@"; }
k create configmap cq-dashboard --from-file=campus.json=monitor/cluster.json
k label configmap cq-dashboard grafana_dashboard=1
helm upgrade --install cq-monitor kube-prometheus-stack \
  --repo https://prometheus-community.github.io/helm-charts \
  --kube-context tallat029 -n cq029 -f monitor/values.yaml --wait --timeout 12m
k get pods -o wide > results/monitors.txt
