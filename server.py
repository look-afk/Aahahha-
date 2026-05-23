from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# 🔐 Keys from Railway Environment Variables
KEY1 = os.getenv("KEY1")
KEY2 = os.getenv("KEY2")
KEY3 = os.getenv("KEY3")

APIS = [
    {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "key": KEY1,
        "model": "meta-llama/llama-3-8b-instruct"
    },
    {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "key": KEY2,
        "model": "mistralai/mistral-7b-instruct"
    },
    {
        "url": "https://openrouter.ai/api/v1/chat/completions",
        "key": KEY3,
        "model": "qwen/qwen-2.5-7b-instruct"
    }
]


def call_ai(api, prompt):
    if not api["key"]:
        return None

    r = requests.post(
        api["url"],
        headers={
            "Authorization": f"Bearer {api['key']}",
            "Content-Type": "application/json"
        },
        json={
            "model": api["model"],
            "messages": [{"role": "user", "content": prompt}]
        },
        timeout=20
    )

    if r.status_code == 200:
        return r.json()["choices"][0]["message"]["content"]

    return None


@app.route("/ask", methods=["POST"])
def ask():
    data = request.json or {}
    prompt = data.get("prompt", "")

    if not prompt:
        return jsonify({"error": "No prompt provided"}), 400

    for api in APIS:
        try:
            result = call_ai(api, prompt)
            if result:
                return jsonify({"response": result})
        except Exception:
            continue

    return jsonify({"response": "ALL AI SERVERS FAILED"}), 500


@app.route("/")
def home():
    return "AI Router is running"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))