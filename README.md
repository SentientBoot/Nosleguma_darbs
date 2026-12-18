# Instrumentu aprites uzskaites sistēma

Python/Flask lietotne instrumentu uzskaitei ar SQL datubāzi. Paraugdati ir izdomāti.

## Palaišana lokāli

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe iestatijumi.py
.\.venv\Scripts\python.exe -m flask --app app sagatavot-datubazi
.\.venv\Scripts\python.exe app.py
```

Servera palaišana ar Waitress: `python server.py` attiecīgajā Python vidē.
Automātiskās pārbaudes: `python -m unittest discover -s tests -v`.

Render konfigurācija: `render.yaml`; publicētajā vidē nepieciešama PostgreSQL datubāze.
Privātos iestatījumus glabā vides mainīgajos. `.env`, datubāzes failus un virtuālo vidi Git neiekļauj.
