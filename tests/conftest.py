"""Force simulation mode before LangRover modules read the environment."""

import os

os.environ["USE_REAL_SENSORS"] = "false"
os.environ["USE_REAL_CAMERA"] = "false"
os.environ["USE_REAL_VISION"] = "false"
os.environ["USE_GPIO_ACTIONS"] = "false"
