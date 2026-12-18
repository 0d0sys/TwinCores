# canvas-bridge-launch.py - spawns the bridge server fully detached
# (DETACHED_PROCESS: no console window, survives the parent's exit),
# then exits immediately so RunCommand returns right away.
# NOTE: cmd /c start and wscript/.vbs both failed on this system
# (quote mangling / VBScript disabled on newer Win11 builds).
# Machine-independent: the interpreter is whatever ran this file
# (Load.ini invokes it via the #Python# variable), and the bridge
# path is resolved relative to this script's own location.
import subprocess
import sys
import os

DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_NO_WINDOW = 0x08000000

subprocess.Popen(
    [
        sys.executable,
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "canvas-bridge.py"),
    ],
    creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW,
    stdin=subprocess.DEVNULL,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    close_fds=True,
)
