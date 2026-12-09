"""Start the lab locally: python run.py  (then open http://127.0.0.1:5000)."""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("LAB_PORT", "5000"))
    app.run(host="127.0.0.1", port=port, debug=False)
