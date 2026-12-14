# DevOps Phase-2 MVP

Flask MVP + Docker + Kubernetes + GitHub Actions CI/CD + Prometheus/Grafana/Loki.

**Team:** _name (SAP), name (SAP)_ — _list contributions_

## Architecture
```
Developer -> GitHub (PR -> main) -> GitHub Actions (lint, test, build, Trivy scan, push)
          -> ghcr.io -> Kubernetes (rolling update) -> Prometheus / Loki+Promtail -> Grafana
```
(Export a high-res diagram of this for submission item 4, e.g. with draw.io.)

## API
| Method | Path | Description |
|---|---|---|
| GET | `/` | UI with footer `App Version: vX` |
| GET | `/health` | status + version |
| GET/POST | `/api/items` | list / add item (`{"name": "..."}`) |
| GET | `/fail` | returns 500 (to test alert) |
| GET | `/metrics` | Prometheus metrics |

## Run locally
```
docker compose up --build      # app :8000, Prometheus :9090
```

## Deploy
1. Create a cluster (K3s on Oracle Free Tier / Civo / Minikube).
2. Edit `k8s/deployment.yaml` image `ghcr.io/OWNER/REPO` to your repo (lowercase).
3. `kubectl create ns mvp` then create secret: `kubectl -n mvp create secret generic mvp-secret --from-literal=DB_URL=x`
4. Monitoring: `./scripts/setup-monitoring.sh`
5. GitHub repo -> Settings -> Secrets -> add `KUBE_CONFIG` = `base64 -w0 ~/.kube/config`
6. Make the ghcr package public (Packages -> package settings) so the cluster can pull it.
7. Settings -> Branches -> protect `main` (require PR + review).

## Live verification (Task 2.5)
Edit `src/version.py` -> `APP_VERSION = "v1.0.1 - Live Change Verified"`, open a PR, merge, watch the Actions run, refresh the app URL.

## Test the alert
`for i in $(seq 1 200); do curl -s <URL>/fail > /dev/null; done`
