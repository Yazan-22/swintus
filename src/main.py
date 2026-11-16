from .gui import main
from dotenv import load_dotenv
from pathlib import Path

if __name__ == "__main__":
    load_dotenv(Path(__file__).resolve().parent.parent / ".env", override=True)
    main()
