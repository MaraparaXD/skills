"""Check the security settings enforced inside the running Linux container."""
import os
from pathlib import Path


def verify(condition, message):
    if not condition:
        raise SystemExit(message)


cgroup = Path("/sys/fs/cgroup")
memory = int((cgroup / "memory.max").read_text())
swap = int((cgroup / "memory.swap.max").read_text())
quota, period = map(int, (cgroup / "cpu.max").read_text().split())
pids = int((cgroup / "pids.max").read_text())
verify(memory == 256 * 1024**2 and swap == 0, "Unexpected memory or swap limit")
verify(quota * 4 == period, "Unexpected CPU quota")
verify(pids == 32, "Unexpected process limit")
verify(os.getuid() == 10001 and os.getgid() == 10001, "Unexpected runtime identity")

status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
verify(int(status["CapBnd"], 16) == int(status["CapEff"], 16) == 0, "Capabilities are available")
verify(status["NoNewPrivs"].strip() == "1" and status["Seccomp"].strip() == "2",
       "Unexpected privilege or seccomp configuration")
mounts = [line.split() for line in Path("/proc/self/mountinfo").read_text().splitlines()]
verify(any(parts[4] == "/" and "ro" in parts[5].split(",") for parts in mounts),
       "Container root filesystem is writable")
verify({path.name for path in Path("/sys/class/net").iterdir()} == {"lo"},
       "Container has a network interface besides loopback")
verify(not Path("/var/run/docker.sock").exists(), "Docker socket is present")
print(f"Enforced: memory={memory} bytes swap={swap} CPU={quota}/{period} pids={pids} uid={os.getuid()}")
print("Read-only root, loopback only, no Docker socket or capabilities, seccomp, no-new-privileges.")
