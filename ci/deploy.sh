set -euo pipefail
if minikube profile list -o json | grep -q tallat029; then
  echo "Reserved profile already exists. Use a clean dedicated agent."
  exit 1
fi
minikube start -p tallat029 --driver=docker --keep-context --addons=metrics-server
touch results/cluster-started
k() { kubectl --context tallat029 -n cq029 "$@"; }
k create namespace cq029
printf %s "$DB_PASSWORD" | k create secret generic cq-db --from-file=password=/dev/stdin
envsubst '${PREFIX} ${TAG}' < k8s/application.yaml | k apply -f -
for s in db store queueapi web; do
  k rollout status "deployment/$s" --timeout=5m
done
k get deploy,svc,pv,pvc,hpa -o wide > results/initial.txt
k run probe --image=python:3.12-slim --restart=Never -- sleep 3600
k wait --for=condition=Ready pod/probe --timeout=180s
k exec probe -- python -c 'import urllib.request as u
for url in ["web:8000/","queueapi:8000/tickets","store:8000/tickets"]:
 print(url,u.urlopen("http://"+url,timeout=6).status)'
