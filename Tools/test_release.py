"""Exercise an exported Windows build from its own directory with no editor.

Pass --isolated to require the folder contains only the embedded executable.
The optional socket sampling observes this child process only. No connection
is made, no external service is contacted and no machine settings are changed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

import numpy as np
import psutil
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]


def run(exe, folder, name, arguments, expected, timeout=180):
    log = folder / f"{name}.log"
    cmd = [str(exe), "--log-file", str(log), *arguments]
    start = time.monotonic()
    game = subprocess.Popen(cmd, cwd=exe.parent, creationflags=subprocess.CREATE_NO_WINDOW)
    child = psutil.Process(game.pid)
    peak = checks = sockets = 0
    try:
        while game.poll() is None:
            try:
                # Store counts only. The test does not collect endpoint addresses.
                sockets += len(child.net_connections(kind="inet"))
                peak = max(peak, child.memory_info().rss)
                checks += 1
            except psutil.NoSuchProcess:
                break
            if time.monotonic() - start > timeout:
                raise TimeoutError(f"{name} exceeded {timeout} seconds")
            time.sleep(.25)
    finally:
        if game.poll() is None:
            try:
                game.wait(3)
            except subprocess.TimeoutExpired:
                game.terminate()
                game.wait(10)
    lines = log.read_text(encoding="utf-8",errors="replace")
    if game.returncode or any(t not in lines for t in expected) or re.search(r"ERROR:|WARNING:|CHECK FAILED",lines):
        raise RuntimeError(f"{name} failed (exit {game.returncode})\n{lines[-2500:]}")
    if not checks or sockets:
        raise RuntimeError(f"{name} saw {sockets} endpoints over {checks} checks")
    print(lines.strip(),flush=True)
    print(f"{name}: {checks} checks, {sockets} endpoints, peak working set {peak/2**20:.1f} MiB",flush=True)
    return {"exit":game.returncode,"socket_samples":checks,"observed_endpoints":sockets,
            "working_set_peak_mib":round(peak/2**20,2),
            "elapsed_seconds":round(time.monotonic()-start,3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--executable",type=Path,default=ROOT / "Distribution/Brackenwood/Brackenwood.exe")
    parser.add_argument("--output",type=Path,default=ROOT / ".build/release_checks")
    parser.add_argument("--isolated",action="store_true")
    parser.add_argument("--skip-headless",action="store_true")
    args = parser.parse_args()
    exe = args.executable.resolve(strict=True)
    out = args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if args.isolated and list(exe.parent.iterdir()) != [exe]:
        raise RuntimeError("Copy only Brackenwood.exe to a separate directory for this test.")
    with exe.open("rb") as source:
        report = {"exe_sha256":hashlib.file_digest(source,"sha256").hexdigest(),
                  "exe_bytes":exe.stat().st_size, "isolated":args.isolated}
    if not args.skip_headless:
        report["headless"] = run(exe,out,"headless",[
            "--headless","--fixed-fps","60","--quit-after","4300","--","--verify"],
            ["VERIFY | 71 passed | 0 failed","sending Escape"])
    report["game"] = run(exe,out,"game",[
        "--windowed","--resolution","1920x1080","--disable-vsync","--audio-driver","Dummy",
        "--fixed-fps","60","--quit-after","4300","--","--verify","--quality=high","--size=1920x1080"],
        ["(1920.0, 1080.0)","DISPLAY | tested F1, F4, F2, F3 and restored high",
         "VERIFY | 92 passed | 0 failed","sending Escape"])
    mix = out / "walk.wav"
    report["audio"] = run(exe,out,"audio",[
        "--windowed","--resolution","960x540","--quit-after","3200","--",
        f"--audio-check={mix}","--quality=high","--size=960x540"],
        ["MIX | OK","leaves"])
    samples, rate = sf.read(mix,always_2d=True)
    peak = abs(samples).max()
    rms = np.sqrt(np.mean(samples**2))
    if len(samples) / rate < 6 or not .005 < peak < 1. or rms < .0001:
        raise RuntimeError("Mixer recording is too short, silent or clipped.")
    report["audio"].update(length_seconds=round(len(samples)/rate,3), channels=samples.shape[1],
                           rate_hz=rate,peak_dbfs=round(20*np.log10(peak),2),
                           rms_dbfs=round(20*np.log10(rms),2))
    data = json.dumps(report,indent=2)
    print(data)
    (out/"checks.json").write_text(data+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
