from dotenv import load_dotenv

load_dotenv()  # loads .env in local dev; no-op in prod where env vars are injected

from app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
