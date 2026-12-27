import sys
from pathlib import Path

from . import engine
from streamlit.web import cli

if __name__ == "__main__":
    engine.start()
    dashboard = Path(__file__).resolve().parent.parent / "app.py"
    sys.argv = ["streamlit", "run", str(dashboard), "--server.address=127.0.0.1",
                "--server.fileWatcherType=none", "--browser.gatherUsageStats=false",
                *sys.argv[1:]]
    sys.exit(cli.main())
