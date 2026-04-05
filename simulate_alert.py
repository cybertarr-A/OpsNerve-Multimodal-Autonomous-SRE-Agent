import requests
import json
import uuid
import base64
import io
import matplotlib.pyplot as plt
from datetime import datetime, timezone

WEBHOOK_URL = "http://localhost:8000/api/v1/alerts/incoming"

def generate_dashboard_image():
    """Generates a realistic metric graph showing a memory leak spike."""
    plt.figure(figsize=(6, 4))
    # Simulating normal memory usage, a sudden spike, and a crash drop
    time_series = [10, 12, 11, 15, 20, 35, 60, 95, 99, 100, 0, 0]
    plt.plot(time_series, color='red', marker='o', linewidth=2)
    plt.title("Pod Memory Usage (%)")
    plt.ylabel("Memory %")
    plt.xlabel("Time (mins)")
    plt.grid(True)
    
    # Save to memory buffer as PNG
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    
    # Convert to Base64 string
    return base64.b64encode(buf.getvalue()).decode('utf-8')

def fire_alert():
    print("📸 Generating mock Grafana dashboard image...")
    b64_image = generate_dashboard_image()

    payload = {
        "alert_id": f"evt-{uuid.uuid4().hex[:8]}",
        "service_name": "payment-gateway-pod",
        "severity": "CRITICAL",
        # 🚀 Modern 2026 standard for timezone-aware UTC timestamps
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "raw_logs": """
[ERROR] 2026-04-05T14:32:11Z - OutOfMemoryError: Java heap space
[FATAL] 2026-04-05T14:32:12Z - Process killed by kernel (OOMKilled)
[INFO]  2026-04-05T14:32:13Z - Pod restarted, crash loop back-off initiated
        """,
        "dashboard_image_b64": b64_image
    }

    try:
        print(f"🚀 Sending multimodal alert to {WEBHOOK_URL}...")
        response = requests.post(WEBHOOK_URL, json=payload)
        
        if response.status_code == 200:
            print("\n✅ Success! Agent Response:")
            print(json.dumps(response.json(), indent=2))
        else:
            print(f"❌ Failed. Status Code: {response.status_code}\n{response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Is your FastAPI server running?")

if __name__ == "__main__":
    fire_alert()