from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

# Allow CORS for POST from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST"],
    allow_headers=["*"],
)

# Mock data - replace this with your actual q-vercel-latency.json reading
mock_data = {
    "apac": [
        {"latency_ms": 150, "uptime": 0.98},
        {"latency_ms": 200, "uptime": 0.99},
        {"latency_ms": 170, "uptime": 0.97},
    ],
    "emea": [
        {"latency_ms": 160, "uptime": 0.99},
        {"latency_ms": 190, "uptime": 0.98},
        {"latency_ms": 185, "uptime": 0.97},
    ],
}

@app.post("/latency")
async def analytics(request: Request):
    # Parse the JSON body
    body = await request.json()
    regions = body["regions"]
    threshold = body["threshold_ms"]

    result = {}

    for region in regions:
        # Get data for this region (real code would read from your JSON file)
        region_data = mock_data.get(region, [])
        if len(region_data) == 0:
            result[region] = {
                "avg_latency": 0.0,
                "p95_latency": 0.0,
                "avg_uptime": 0.0,
                "breaches": 0
            }
            continue

        # Extract latencies and uptimes
        latencies = [d["latency_ms"] for d in region_data]
        uptimes = [d["uptime"] for d in region_data]

        # Calculate avg latency
        avg_latency = sum(latencies) / len(latencies)

        # Calculate p95 (simplified; for real 95th percentile, use statistics.quantiles)
        sorted_latencies = sorted(latencies)
        p95_index = int(0.95 * len(sorted_latencies))
        if p95_index >= len(sorted_latencies):
            p95_index = len(sorted_latencies) - 1
        p95_latency = sorted_latencies[p95_index]

        # Calculate avg uptime
        avg_uptime = sum(uptimes) / len(uptimes)

        # Count breaches (latency > threshold)
        breaches = sum(1 for lat in latencies if lat > threshold)

        result[region] = {
            "avg_latency": round(avg_latency, 2),
            "p95_latency": round(p95_latency, 2),
            "avg_uptime": round(avg_uptime, 4),
            "breaches": breaches,
        }

    return result
