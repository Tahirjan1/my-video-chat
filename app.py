from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>My Video Chat</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {
                font-family: Arial, sans-serif;
                text-align: center;
                background: #111827;
                color: white;
                padding: 50px 20px;
            }

            .box {
                max-width: 500px;
                margin: auto;
                padding: 30px;
                background: #1f2937;
                border-radius: 15px;
            }

            button {
                padding: 12px 25px;
                border: none;
                border-radius: 8px;
                background: #2563eb;
                color: white;
                font-size: 16px;
            }
        </style>
    </head>

    <body>
        <div class="box">
            <h1>🎥 My Video Chat</h1>
            <p>Welcome to my video chat website</p>
            <button>Start Video Chat</button>
        </div>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
