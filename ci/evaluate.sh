set -euo pipefail
k() { kubectl --context tallat029 -n cq029 "$@"; }
k create configmap traffic --from-file=tests/locustfile.py
k run load --image=locustio/locust:2.37.14 --restart=Never \
  --overrides='{"spec":{"volumes":[{"name":"traffic","configMap":{"name":"traffic"}}],"containers":[{"name":"load","image":"locustio/locust:2.37.14","command":["sleep","3600"],"volumeMounts":[{"name":"traffic","mountPath":"/scripts"}]}]}}'
k wait --for=condition=Ready pod/load --timeout=240s
sample() {
  date -u
  k get hpa web
  k get pods -l app=web
  k top pod || true
}
traffic() {
  k exec load -- locust -f /scripts/locustfile.py --headless \
    -H http://web:8000 -u "$1" -r 2 -t "$2" --csv "/tmp/$3" \
    > "results/$3.log" 2>&1 &
  pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    sample >> "results/$3-resources.txt"
    sleep 10
  done
  wait "$pid"
  k exec load -- cat "/tmp/$3_stats.csv" > "results/$3.csv"
}
traffic 2 60s normal
k patch hpa web --type merge -p '{"spec":{"maxReplicas":2}}'
k scale deployment web --replicas=2
k rollout status deployment/web --timeout=2m
traffic 20 90s fixed
k patch hpa web --type merge -p '{"spec":{"maxReplicas":6}}'
traffic 20 150s scaling
test "$(k get deploy web -o jsonpath='{.status.readyReplicas}')" -gt 2
traffic 20 90s scaled
watch_site() {
  k exec probe -- python -u -c 'import time, urllib.request as u
while True:
 try:
  assert b"Recent tickets" in u.urlopen("http://web:8000/",timeout=3).read()
  print(time.time(),"OK")
 except Exception as e: print(time.time(),"FAIL",e)
 time.sleep(.5)' > "results/$1.txt" &
  watcher=$!
  sleep 4
}
finish_watch() {
  sleep 5
  kill "$watcher" || true
  grep -q OK "results/$1.txt"
  if grep -q FAIL "results/$1.txt"; then return 1; fi
}
watch_site recovery
victim=$(k get pod -l app=web -o jsonpath='{.items[0].metadata.name}')
k get pods -l app=web > results/before.txt
k delete pod "$victim" --grace-period=1
k rollout status deployment/web --timeout=180s
k get pods -l app=web > results/after.txt
finish_watch recovery
watch_site update
k set image deployment/web web="$PREFIX-web:$TAG-v2"
k rollout status deployment/web --timeout=180s
k rollout history deployment/web > results/revisions.txt
finish_watch update
k exec probe -- python -c 'import urllib.request as u
assert b"HELP DESK / v2" in u.urlopen("http://web:8000/").read()' 
