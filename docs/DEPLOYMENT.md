# Deployment preparation (not deployed)

This is a future runbook for `/opt/engineering-skills-hub/`. Nothing in this runbook has been executed on the VPS. The design follows the decision to use Python venv and MCP stdio over SSH, without Docker or a public MCP port.

## Layout and identities

```text
/opt/engineering-skills-hub/
  current -> releases/<commit>
  previous -> releases/<prior-commit>
  releases/<commit>/       # root:root, read/execute only to runtime user
  .source/                 # deployment administrator only
```

Create a dedicated `engineering-hub` user with no sudo, Docker, or shared group membership. Keep release checkout and venv owned by root/deployment administrator; grant the service account read/execute only. Release artifacts are addressed by full immutable Git commit. Local hub state is limited to code/policy; there is no application database to back up. Back up the selected policy/profile separately and retain at least the current and previous release.

The repo contains staged scripts in `deploy/`; they are templates and have not been executed against a host. The install/update scripts require an administrator, `git`, `uv`, Python 3.14, and a pre-created runtime account. They fetch an explicit commit ID, build a fresh venv, run the stdio smoke test as the runtime account, make the tree read-only, then atomically switch symlinks. `rollback-release.sh` swaps `current` and `previous`; `diagnose.sh` checks policy JSON, permissions and a local stdio smoke test. Review the scripts and test them in a disposable Linux VM before approving production use.

Suggested initial staging commands, after a separately approved bootstrap:

```sh
sudo install -d -o root -g root -m 0755 /opt/engineering-skills-hub
sudo install -D -o root -g root -m 0644 deploy/engineering-skills-hub-locks.conf /etc/tmpfiles.d/engineering-skills-hub.conf
sudo systemd-tmpfiles --create /etc/tmpfiles.d/engineering-skills-hub.conf
sudo deploy/install-release.sh FULL_40_OR_64_CHARACTER_COMMIT
```

The MCP accepts up to eight concurrent tool calls per session; further calls are rejected with a bounded error. The tmpfiles rule creates a private runtime lock directory for a maximum of three concurrent MCP SSH sessions. The forced-command wrapper uses `flock` slots and starts the MCP under a user systemd scope with `CPUQuota=15%`, `MemoryMax=256M`, `TasksMax=24`, and `RuntimeMaxSec=4h` per session. These are cgroup limits, not advisory `ulimit`s; systemd scopes support runtime limits and resource-control properties ([systemd.scope](https://www.freedesktop.org/software/systemd/man/latest/systemd.scope.html), [systemd.resource-control](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)). Before production, validate that `systemd-run --user --scope` applies these properties for the dedicated SSH account on the VPS. If the cgroup controller, user manager, or delegation cannot enforce them, fail closed and redesign; do not silently fall back. Three sessions cap aggregate MCP memory at 768 MiB and CPU quota at 45% of one CPU, leaving the existing VPS services headroom. Re-evaluate against measured peak usage before enabling.

## SSH design (future approval required)

Generate a dedicated client key locally and retain its private half only on that client:

```powershell
ssh-keygen -t ed25519 -a 64 -f "$env:USERPROFILE\.ssh\engineering_skills_hub" -C "engineering-skills-hub"
```

Verify the VPS host key using a trusted channel before accepting it. Add only the public key to the dedicated account's `authorized_keys`; do not forward an agent. Suggested key restriction, after checking `sshd -T` and the installed OpenSSH version:

```text
restrict,command="/opt/engineering-skills-hub/current/deploy/forced-command.sh" ssh-ed25519 AAAA_REPLACE_WITH_PUBLIC_KEY engineering-skills-hub
```

The wrapper rejects any non-empty `SSH_ORIGINAL_COMMAND`, selects the immutable `current` release, acquires a concurrency slot, and runs only `python -m hub.server`. A project-specific key can pin a reviewed profile in the server-owned key command, e.g. `command="/opt/engineering-skills-hub/current/deploy/forced-command.sh project-a"`; the client cannot choose a profile. Keep the account shell able to execute the forced command; key-level `restrict` disables forwarding, PTY, and user rc. No requested command is evaluated. The SSH client sends no credentials to the MCP process; the dedicated key authenticates the transport only.

Current effective hardening includes `AllowUsers tiago` in an SSH drop-in. A future minimal change must edit the active directive to `AllowUsers tiago engineering-hub`, preserving all other settings. Do not add a duplicate directive without confirming OpenSSH's effective first-value behavior. Before any future SSH edit: keep an independent administrative session open; save the exact file and mode; inspect all `Include` files; capture `sshd -T -C user=engineering-hub,host=<server>,addr=<client-ip>`; validate syntax with `sshd -t`; stage a timed rollback of the exact file; apply; re-check `sshd -T`; test a second independent key-based login and forced command; only then cancel rollback. Do not change UFW, Nginx, existing keys or running services.

## Client setup and verification

The future SSH client examples are in [INTEGRATIONS.md](INTEGRATIONS.md). Use a distinct key and `StrictHostKeyChecking yes`, `IdentitiesOnly yes`, `BatchMode yes`, and `ForwardAgent no`. Merge settings; never overwrite the whole client config. Client/server profile mapping must be fixed by a key-specific wrapper or server-side environment, not selected via a model tool argument. Use allowlisted project profiles only after policy review.

Before enabling a release: run `deploy/diagnose.sh` as an administrator, then from each client perform MCP initialize, list tools, `get_hub_info`, `list_skills`, read one curated skill, verify a disabled legacy ID is rejected, and end the session. Run each client in its own isolated configuration. No client smoke against the VPS has been run.

## Logs, health, backup, updates

The service is session-per-SSH, so it has no daemon port or external health endpoint. Client initialize/list/read calls are the health check. Keep MCP stdio protocol on stdout and operational errors on stderr; never log skill contents, tool arguments, environment variables, or auth data. The server currently has no dedicated audit event sink; decide whether metadata-only journal events are needed before production. systemd scope resource accounting can be reviewed with `systemd-cgtop`/`systemctl --user` in a later authorized session.

Provision `/var/log/engineering-skills-hub` as mode 0700 for the runtime account and install `deploy/engineering-skills-hub-logrotate.conf` into `/etc/logrotate.d/`. Each SSH session writes its own JSONL file, with only tool name, success/error and elapsed milliseconds. It omits arguments, skill IDs, search terms, content, environment and credentials. Logrotate retains 14 daily files; validate the resulting retention and file modes during VM rehearsal. Logging is enabled only when the forced-command wrapper sets its log path.

Back up the policy file, SSH public-key assignment record, script/version identifiers, and release commit IDs. Private keys stay on client devices and are not backed up to the VPS. Updates are explicit pinned commits after CI and review; there is no auto-pull. Build/test a new immutable release, then switch `current`; retain the previous release. Rollback swaps symlinks atomically. Validate recovery in a disposable VM. Future Streamable HTTP over HTTPS would need a separate design with authentication, authorization, TLS, Origin validation, request limits, and Nginx conflict review; no HTTP listener is implemented.
