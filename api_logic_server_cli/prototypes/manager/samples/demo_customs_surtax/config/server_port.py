#!/usr/bin/env python3
"""
One project server runs at a time: they all use the same port (5656). This finds the one that has it, and stops it.

As a server starts, api_logic_server_run.py calls take_port():

  - Started with F5: another project server is stopped, and this one starts.
    (.vscode/launch.json sets APILOGICPROJECT_STOP_OTHER=True)
  - Started any other way (a terminal, your AI assistant): it says which server is running, and does not start.
    So nothing stops the server you are debugging behind your back.

Only project servers are ever stopped: programs running api_logic_server_run.py. Anything else on the port is named.

From a terminal, or VS Code's "Tasks: Run Task":

    python server_port.py          what is running, and these options
    python server_port.py stop     stop it, whoever started it
"""
import logging, os, signal, socket, subprocess, sys, time
from pathlib import Path

PORT = 5656
SERVER = "api_logic_server_run.py"
WINDOWS = os.name == "nt"


def _run(*command: str) -> str:
    """ the command's output; empty if it is not installed, finds nothing or hangs """
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def in_use(port: int) -> bool:
    for host in ("127.0.0.1", "::1"):
        try:
            with socket.create_connection((host, port), timeout=1):
                return True
        except OSError:
            pass
    return False


def _pids(port: int) -> list:
    """ the processes listening on this port (only those this user may see) """
    if WINDOWS:
        rows = [line.split() for line in _run("netstat", "-ano", "-p", "TCP").splitlines()]
        found = [r[4] for r in rows if len(r) == 5 and r[1].endswith(f":{port}") and r[2].endswith(":0")]
    elif Path("/proc/net/tcp").exists():            # Linux, with no tools needed
        sockets = set()
        for table in ("/proc/net/tcp", "/proc/net/tcp6"):
            if Path(table).exists():
                rows = [line.split() for line in Path(table).read_text().splitlines()[1:]]
                sockets |= {f"socket:[{r[9]}]" for r in rows if r[3] == "0A" and int(r[1].rsplit(":", 1)[1], 16) == port}
        found = []
        for process in Path("/proc").glob("[0-9]*"):
            try:
                if any(os.readlink(fd) in sockets for fd in (process / "fd").iterdir()):
                    found.append(process.name)
            except OSError:
                pass  # it ended, or belongs to another user
    else:
        found = _run("lsof", "-nP", "-t", f"-iTCP:{port}", "-sTCP:LISTEN").split()
    return sorted({int(pid) for pid in found} - {0, os.getpid()})


def _command(pid: int) -> str:
    if WINDOWS:
        return _run("powershell", "-NoProfile", "-Command", f"(Get-CimInstance Win32_Process -Filter 'ProcessId={pid}').CommandLine")
    if Path(f"/proc/{pid}/cmdline").exists():
        try:
            return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            return ""
    return _run("ps", "-ww", "-o", "command=", "-p", str(pid))


def _project(pid: int) -> str:
    """ the project's folder: each server runs in its own. Not available on Windows """
    try:
        if Path(f"/proc/{pid}/cwd").exists():
            return os.readlink(f"/proc/{pid}/cwd")
    except OSError:
        return ""
    return next((line[1:] for line in _run("lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn").splitlines() if line.startswith("n")), "")


def running(port: int) -> list:
    """ [(pid, is it a project server, its name, its folder or command)] """
    result = []
    for pid in _pids(port):
        command = _command(pid)
        ours = SERVER in command
        folder = _project(pid) if ours else ""
        name = (Path(folder).name if folder else "a project server") if ours else (Path(command.split(" ")[0]).name if command else "another program")
        result.append((pid, ours, name, folder or command[:100]))
    return result


def stop(port: int) -> tuple:
    """ Stop the project server on this port: ask it to end, and force it if it does not.

    Returns (the names of what was stopped, is the port free) """
    stopped = []
    for pid, ours, name, _ in running(port):
        if not ours:
            continue
        for force in (False, True):
            try:
                if WINDOWS:
                    _run("taskkill", "/F", "/PID", str(pid))
                else:
                    os.kill(pid, signal.SIGKILL if force else signal.SIGTERM)
            except ProcessLookupError:
                pass
            except OSError:
                break  # not permitted
            deadline = time.time() + 5
            while pid in _pids(port) and time.time() < deadline:
                time.sleep(0.2)
            if pid not in _pids(port):
                stopped.append(name)
                break
    deadline = time.time() + 5
    while stopped and in_use(port) and time.time() < deadline:
        time.sleep(0.2)  # the port can stay busy for a moment after the server has ended
    return stopped, not in_use(port)


def _describe(port: int) -> list:
    found = running(port)
    if not found:
        return [f"Port {port} is in use by another program."]
    lines = []
    for pid, ours, name, where in found:
        lines += [f"Port {port} is in use: {name} is {'already running' if ours else 'using it, and is not one of our servers'} (process {pid}).", f"   {where}"]
    return lines


def take_port(port, project_dir):
    """ Called as a server starts, before anything says "Open your Browser". See the top of this file. """
    port = int(port)
    if not in_use(port):
        return
    name, bar = Path(project_dir).name, "*" * 80
    if os.getenv("APILOGICPROJECT_STOP_OTHER", "").upper().startswith("T"):
        stopped, free = stop(port)
        if stopped:
            print(f"\nStopped {', '.join(stopped)}, which was using port {port}.\nStarting {name}\n", flush=True)
        if free:
            return
    lines = _describe(port)
    for pid in [pid for pid, ours, _, _ in running(port) if ours]:
        lines += ["", "To stop it, press its Stop button (red square), or in a terminal:", f"   taskkill /F /PID {pid}" if WINDOWS else f"   kill {pid}"]
    print("\n".join(["", bar, f"NOT STARTED: {name}", "", *lines, "", "Then start again.", bar, ""]), flush=True)
    logging.shutdown()
    os._exit(1)  # not sys.exit: a debugger would stop on it


if __name__ == "__main__":
    if sys.argv[1:] == ["stop"]:
        names, is_free = stop(PORT)
        if names:
            print(f"Stopped {', '.join(names)}. Port {PORT} is {'free' if is_free else 'still in use'}.")
        elif is_free:
            print(f"No server is running: port {PORT} is free.")
        else:
            print("\n".join([*_describe(PORT), "Nothing was stopped."]))
        sys.exit(0 if is_free else 1)
    print(__doc__)
    print("Now: " + ("\n     ".join(_describe(PORT)) if in_use(PORT) else f"no server is running, port {PORT} is free."))
    sys.exit(0 if len(sys.argv) == 1 else 2)
