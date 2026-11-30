# Deploying the stock screener on Google Cloud Run

Docker + Cloud Run, instead of Streamlit Community Cloud. No secrets
are needed — the app uses only free, unauthenticated data sources
(Yahoo Finance, Wikipedia, TradingView).

## One-time GCP setup

1. Create a GCP project (or pick an existing one) and make sure
   **billing is enabled** on it — Cloud Run needs a billing account
   even though personal use should stay inside the free tier.
2. Enable the APIs (run once, in Cloud Shell or with the
   `gcloud` CLI authenticated to the project):

   ```bash
   gcloud services enable run.googleapis.com \
       artifactregistry.googleapis.com \
       cloudbuild.googleapis.com
   ```

3. Create an Artifact Registry repo for the image (region
   `europe-west2`, matching the deploy below):

   ```bash
   gcloud artifacts repositories create stock-screener \
       --repository-format=docker \
       --location=europe-west2 \
       --description="Stock screener images"
   ```

## Build and deploy

From the repo root (the folder containing the `Dockerfile`), with
`PROJECT_ID` set to your GCP project id:

```bash
export PROJECT_ID=<your-project-id>

gcloud builds submit \
    --tag europe-west2-docker.pkg.dev/$PROJECT_ID/stock-screener/stock-screener

gcloud run deploy stock-screener \
    --image europe-west2-docker.pkg.dev/$PROJECT_ID/stock-screener/stock-screener \
    --region europe-west2 \
    --port 8080 \
    --allow-unauthenticated \
    --memory 1Gi \
    --cpu 1 \
    --timeout 300 \
    --min-instances 0 \
    --max-instances 2
```

`gcloud run deploy` prints the public service URL when it finishes.
Redeploy after any code change by repeating the two commands — the
image tag is the same, so Cloud Run picks up the new revision.

## Cost

Cloud Run's free tier is 2 million requests per month, plus free
CPU/memory within the monthly allowance — a personal screener with
occasional use should stay free. `--min-instances 0` means the
service scales to zero when idle (first load after idle takes a
few seconds while the container starts); `--max-instances 2` caps
any surprise bill from traffic spikes. Check actual usage in the
GCP console under Cloud Run → stock-screener → Metrics, and set a
budget alert on the project if you want a safety net.

## Notes

- The container listens on port 8080 (`EXPOSE 8080` in the
  `Dockerfile`, `--port 8080` on deploy) — that is the port Cloud Run
  expects.
- `--timeout 300` gives the app 5 minutes per request, which covers
  the first data fetch (Wikipedia + Yahoo + TradingView, a few
  seconds) with plenty of headroom.
- No environment variables or secrets are required.
