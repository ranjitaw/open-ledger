import os

from dotenv import load_dotenv
load_dotenv()

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from cli import commands, event_listeners

app = App(token=os.environ["SLACK_BOT_TOKEN"])
commands.register_commands(app)
event_listeners.register_listeners(app)

if __name__ == "__main__":
    SocketModeHandler(
        app,
        os.environ["SLACK_APP_TOKEN"]
    ).start()