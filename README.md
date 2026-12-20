# CampusQueue
Three Python services and PostgreSQL power a student help-desk queue. This is a disposable teaching lab. Use synthetic data only.

## Run on Docker Desktop
Use Bash from the repository root with Docker Compose, Chrome and a Python environment containing pytest, selenium and locust. On Windows use Git Bash or the PowerShell commands below. The published ports bind to loopback.

```powershell
$env:DB_PASSWORD = [guid]::NewGuid().ToString("N")
$env:GF_PASSWORD = [guid]::NewGuid().ToString("N")
foreach ($s in "web","queueapi","store") {
  docker build -t cq029-${s}:dev -f $s/Dockerfile .
  docker build --target test -t cq029-$s-test -f $s/Dockerfile .
  docker run --rm cq029-$s-test python -m pytest -q
}
docker compose -f compose.yaml -f monitor/compose.yml up -d
python -m pytest tests --junitxml=results/browser.xml
python -m locust -f tests/locustfile.py --headless -H http://127.0.0.1:18029 -u 20 -r 3 -t 35s --csv results/load
```

Wait for http://127.0.0.1:18029 to show Recent tickets before starting the tests. Grafana opens at http://127.0.0.1:13029/d/cq029/campusqueue-docker and Prometheus at http://127.0.0.1:19029. Keep the same DB_PASSWORD if reusing the database volume. To discard this lab's containers and data, run `docker compose -f compose.yaml -f monitor/compose.yml down -v` in the same shell.

## Jenkins and Minikube
Use a dedicated, disposable Linux agent labelled **cq-linux** with Docker Pipeline support, Git, Compose, Chrome, Python with Selenium and pytest, Minikube, kubectl, Helm, envsubst and curl. Supply enough free disk space for the Docker VM, image layers and cluster. Do not share this agent with other jobs. Reserve the profile tallat029 and project cq029 for this pipeline. Cleanup deletes the profile and lab volumes.

Install Git, GitHub, Pipeline, Docker Pipeline, JUnit and Credentials Binding in Jenkins. Configure username/token credential dockerhub and Secret Text cq-db-password. Create a Pipeline from SCM using this repository's main branch and Jenkinsfile. Set the HUB parameter to your Docker Hub username. Configure its default in the Jenkinsfile for webhook builds. Use public image repositories or add an image pull secret before deploying private images. Run the job manually first. Add a GitHub push webhook to the controller's HTTPS /github-webhook/ endpoint using the matching webhook secret and inspect the delivery and checkout log.

The pipeline publishes JUnit reports and archives results before a ten-minute verification window. During that window, use kubectl --context tallat029 -n cq029 get deploy,hpa,pods,pvc and port-forward svc/cq-monitor-grafana 3000:80 in that namespace. The Kubernetes monitoring stack uses monitor/values.yaml and monitor/cluster.json. The Docker dashboard has separate queries. The lab does not require public access to the cluster.

## Reproducing the comparison
Commit 629c332 contains the unpooled Store implementation. Build its store/Dockerfile with the repository root at that revision as the context. Compare with the current Store in an isolated Compose project using the same empty database, one replica per service and the Locust command above. Repeat in original, pooled, pooled, original order. Raw results and the student report are intentionally kept off GitHub.
