import os

from flask import Flask, jsonify, render_template, request

from generator import generate

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or {}
    result = generate(
        topic=data.get("topic", ""),
        video_type=data.get("video_type", "种草"),
        platform=data.get("platform", "抖音"),
        duration=data.get("duration", "30"),
        tone=data.get("tone", "轻松"),
    )
    return jsonify(
        {
            "titles": result.titles,
            "hook": result.hook,
            "body": result.body,
            "cta": result.cta,
            "hashtags": result.hashtags,
            "tips": result.tips,
        }
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "0.0.0.0")
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(debug=debug, host=host, port=port)
