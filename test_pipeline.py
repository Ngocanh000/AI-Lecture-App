import requests, time, json

BASE = "http://localhost:8000"

with open("test.mp3", "rb") as f:
    res = requests.post(BASE + "/api/upload",
                        files={"file": ("test.mp3", f, "audio/mpeg")})
task_id = res.json()["task_id"]
print("Task ID:", task_id)

for i in range(60):
    time.sleep(5)
    data = requests.get(BASE + "/api/status/" + task_id).json()
    print(str(i*5) + "s:", data["status"], data.get("progress",0), "%")
    if data["status"] in ("COMPLETED", "FAILED"):
        break

print(json.dumps(data, ensure_ascii=False, indent=2))