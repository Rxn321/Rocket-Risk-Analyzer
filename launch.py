import sys
import engine
from streamlit.web import cli

if __name__ == "__main__":
    engine.start()
    sys.argv = ["streamlit", "run", "app.py", "--server.address=127.0.0.1",
                "--server.fileWatcherType=none", "--browser.gatherUsageStats=false",
                *sys.argv[1:]]
    sys.exit(cli.main())
