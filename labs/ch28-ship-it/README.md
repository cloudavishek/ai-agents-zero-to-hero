# Lab Ticket CH28: Ship it

**Time:** about 2–3 hours, in four stops · **Needs:** labs 16, 20, 26. Docker for stops 2–4; `kind`, `kubectl` and `helm` for stops 3–4; `terraform` optional

Yantra goes from a script on your laptop to a service on Kubernetes, one step at a time. Each stop works on its own: stop wherever you like and come back later.

## Stop 1: a web API (no Docker yet)

```bash
cd labs/ch28-ship-it
export YANTRA_API_KEY=demo-key          # Windows PowerShell: $env:YANTRA_API_KEY="demo-key"
uvicorn app.main:app --port 8080
# in another terminal:
curl -H "X-API-Key: demo-key" -H "Content-Type: application/json" \
     -d '{"question": "Which store has the most refunds?"}' localhost:8080/ask
pytest -q app/tests                     # the API's tests, with a fake agent
```

Open http://localhost:8080/docs for the automatic API page.

## Stop 2: a container

```bash
# from the repo root (the build needs several labs; .dockerignore lets in only those)
docker build -f labs/ch28-ship-it/Dockerfile -t yantra-api:0.1.0 .
docker run --rm -p 127.0.0.1:8080:8080 -e YANTRA_API_KEY=demo-key \
  -e LLM_BASE_URL=http://host.docker.internal:11434/v1 --add-host host.docker.internal:host-gateway \
  yantra-api:0.1.0
```

Or with Compose: put `YANTRA_API_KEY=...` in `.env`, then `docker compose --profile app up -d --build`.

## Stop 3: Kubernetes on your laptop (kind)

```bash
cd labs/ch28-ship-it
kind create cluster --name yantra --config kind-config.yaml
kind load docker-image yantra-api:0.1.0 --name yantra
kubectl apply -f k8s/00-namespace.yaml -f k8s/10-configmap.yaml
kubectl -n yantra create secret generic yantra-secrets \
  --from-literal=YANTRA_API_KEY=demo-key --from-literal=LLM_API_KEY=ollama
kubectl apply -f k8s/30-deployment.yaml -f k8s/40-service.yaml
kubectl -n yantra get pods -w           # wait for 2/2 Running, then Ctrl+C
curl localhost:8080/health
```

**Linux note:** inside kind, `host.docker.internal` may not resolve. Use your laptop's IP in `k8s/10-configmap.yaml`, or a free API (`LLM_BASE_URL`) for this stop.

## Stop 4: the same thing with Helm, then Terraform

```bash
kubectl delete namespace yantra                      # start clean
helm install yantra chart/yantra -n yantra --create-namespace   # after creating the secret again
helm upgrade yantra chart/yantra -n yantra --set replicaCount=3
# or let Terraform do namespace + secret + Helm release:
cd terraform && terraform init && terraform apply -var="yantra_api_key=demo-key"
```

Release automation: `.github/workflows/ship-yantra.yml` tests, builds and pushes the image to ghcr.io when you push a tag like `v0.1.0`.

## Tasks

1. Stop 1: ask three questions, including one the input guard blocks. Read `/metrics`.
2. Stop 2: `docker run` the image, then `docker exec` into it and try to find `.env`. (You shouldn't.)
3. Stop 3: delete one pod (`kubectl -n yantra delete pod <name>`) while calling `/health` in a loop. Did users notice?
4. Stop 4: change `LLM_MODEL` in `values.yaml` and `helm upgrade`. Why do the pods restart?
5. Clean up: `kind delete cluster --name yantra`.
6. **Security checklist:** the API needs a key; the container runs as a non-root user on a read-only file system; secrets come from Kubernetes Secrets, never the image; ports are bound to 127.0.0.1. What would you add before putting it on the internet (HTTPS, rate limits, a proper identity provider)?

## Done when

The same image answers questions as a script, a container and a pod, and no secret is in the image or in git.

**Tested:** stop 1 and the API tests on Linux (Python 3.13); Kubernetes manifests and chart templates validated against the Kubernetes 1.33 schema. **Untested here:** the Docker build, kind, Helm and Terraform runs (the build environment had no Docker Hub access). Please report anything that misbehaves.
