"""Instrumentu aprites sistēmas sākuma lapa."""

from flask import Flask

app = Flask(__name__)


@app.get("/")
def sakumlapa():
    return """<!doctype html>
<html lang="lv">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Instrumentu aprites uzskaites sistēma</title>
</head>
<body>
    <h1>Instrumentu aprites uzskaites sistēma</h1>
    <p>Lietotnes pamats darbojas.</p>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
