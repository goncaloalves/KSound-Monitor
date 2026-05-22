import os
import sys

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    plugins_path = os.path.join(sys._MEIPASS, "qt-plugins")
    if os.path.isdir(plugins_path):
        existing = os.environ.get("QT_PLUGIN_PATH", "")
        if existing:
            os.environ["QT_PLUGIN_PATH"] = plugins_path + os.pathsep + existing
        else:
            os.environ["QT_PLUGIN_PATH"] = plugins_path
