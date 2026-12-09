"""照 jobs.json 呼叫 genimg 產圖，同時最多 4 張。

jobs.json：[{"out": "輸出.png", "refs": ["照片", "參考1", "參考2"], "prompt": "..."}]
每張旁邊存一份 <輸出>.prompt.txt，記下完整指令和參考圖。
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

if len(sys.argv) != 2:
    sys.exit(__doc__)
jobs = json.load(open(sys.argv[1]))


def run(job):
    start = time.time()
    with open(job["out"] + ".prompt.txt", "w") as f:
        f.write(job["prompt"] + "\n\nREFS:\n" + "\n".join(job["refs"]) + "\n")
    cmd = ["genimg", "-q", "-o", job["out"]]
    for ref in job["refs"]:
        cmd += ["-r", ref]
    cmd.append(job["prompt"])
    p = subprocess.run(cmd, capture_output=True, text=True)
    status = "ok" if p.returncode == 0 and os.path.exists(job["out"]) else "失敗 " + p.stderr.strip()[-300:]
    return f"{os.path.basename(job['out'])}  {time.time() - start:.0f}s  {status}"


with ThreadPoolExecutor(4) as ex:
    for line in ex.map(run, jobs):
        print(line, flush=True)
