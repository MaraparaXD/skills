# Deploy the Engineering Skills Hub

The production transport is MCP stdio over SSH. Docker Engine and Compose run in rootless mode under the dedicated `engineering-hub` account. The image runs as UID/GID 10001 in a container with no network, no published ports and a read-only root filesystem. Its limits are 256 MiB, no swap, 0.25 CPU and 32 processes. The Hub uses the existing SSH listener, with an exclusive client key restricted to its broker.

## Install or update

An administrator uses the Docker APT repository for Ubuntu and configures rootless Docker with the packaged RootlessKit profile, subordinate IDs and the dedicated systemd user manager. On this deployment the system-wide Docker and containerd units remain masked. Keep CPU, memory and process controllers delegated to the dedicated user service. The daemon uses the `local` logging driver with 10 MiB per file and three files. Confirm Nginx and the Mini ERP before and after changes. References: [Ubuntu installation](https://docs.docker.com/engine/install/ubuntu/), [rootless Docker](https://docs.docker.com/engine/security/rootless/), [Docker firewall behavior](https://docs.docker.com/engine/network/packet-filtering-firewalls/).

From a verified checkout of the feature branch, deploy a full commit after its image workflow has passed:

```sh
sudo bash deploy/deploy-docker.sh FULL_APPROVED_COMMIT
sudo bash deploy/update-docker.sh NEXT_FULL_APPROVED_COMMIT
```

The scripts fetch that exact commit from GitHub, archive it into a read-only release under `/opt/engineering-skills-hub/releases/` and build its image with pinned base digests and the locked Python dependencies. Compose starts the candidate and checks its health. The release script verifies the running container's cgroups and security properties before switching `current`. It retains the previous image and release. Updating or rolling back can end sessions on the former release.

```sh
sudo bash deploy/rollback-docker.sh
```

Rollback starts and verifies the previous image before switching back. Preserve the image, its release and its policy manifest together. Bootstrap scripts for the earlier venv design remain in the repository for reference.

## Restricted SSH access

Install the root-owned wrappers under `/opt/engineering-skills-hub/bin`. Validate the dedicated sudoers fragment with `visudo -cf` before installing it in `/etc/sudoers.d/`. It permits only the exact zero-argument stdio wrapper as `engineering-hub`. The account that owns the rootless socket has no SSH login or sudo entitlement.

Generate a dedicated SSH key on the client and add its public half to the existing approved login's authorized keys with these options:

```text
restrict,command="/opt/engineering-skills-hub/bin/hub-ssh" ssh-ed25519 PUBLIC_KEY engineering-skills-hub
```

Keep an independent administrative SSH session open when changing key registration and verify the host key with the existing trusted record. The broker rejects requested commands, permits up to three sessions, and runs a fixed Compose exec with no TTY. The dedicated account and container have separate identities. The rootless socket stays on the host outside the container and the SSH account has access only to the wrapper.

Use the following SSH arguments as the client stdio command. Replace the placeholders with the verified local key path and target.

```text
ssh -T -o BatchMode=yes -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -i KEY_PATH USER@HOST
```

Separate client setup from authenticated MCP validation, using the client approval and trust prompts when applicable. Run `scripts/smoke_mcp.py -- ssh ...` for a real protocol test over the same transport. This smoke initializes the MCP and exercises its five tools.

## Logs and health

Compose's periodic health check reads build metadata and checks the default catalog. The deployment and rollback scripts then initialize MCP and call all five tools in the candidate before activation. Each user's MCP session carries JSON-RPC on stdout and diagnostic errors on stderr. The broker keeps request arguments and returned content out of service logs. Access can be audited by the server's SSH and sudo events without collecting MCP payloads.
