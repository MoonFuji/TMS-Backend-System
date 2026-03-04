from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok", "service": "optimizer"}


@app.post("/optimize")
def optimize(body: dict):
    job_id = body.get("jobId", "")
    return {
        "jobId": job_id,
        "status": "completed",
        "routes": [],
        "unassigned": [],
    }
