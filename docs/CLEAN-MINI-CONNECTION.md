# Connect the clean-install Mac mini

**Current route:** continue locally on the Mini using the [one-transfer handoff](MINI-LOCAL-HANDOFF.md). The SSH procedure below is retained as prepared history; it is not required. Laptop reachability failed before authentication. Native remote pairing also failed twice at its security-requirements check. No remote session was established.

The owner screenshot confirms M2 Pro/32GiB and macOS27.2/build26B123. It records no selected developer directory and no brew/cmake/ninja on PATH; Xcode.app, conventional Homebrew roots and other library/cache paths still need direct inventory. No target installation or authenticated shell test has run. See [baseline](../results/fresh-user-and-mini-20261105/screenshot-baseline.json).

## Built-in SSH on the same network

The current remote connector has no online Mac mini. For a reachable local-network target, use macOS Remote Login so no additional agent/runtime needs to be installed. The owner turns it on under System Settings > General > Sharing, allowing **Only these users** and selecting the intended local account. This grants SSH/SFTP access as that account. Record the SSH connection line shown there; never post the account password. See [Apple's Remote Login guide](https://support.apple.com/en-au/guide/mac-help/mchlp1066/mac).

No router/port-forwarding changes or broader disk permissions are part of this procedure. Do not enable unrelated sharing services. If the two Macs are not on the same reachable network, choose the connection method before changing settings; a failed Bonjour lookup alone does not prove that they are on different networks.

The helper below runs interactively on the existing control laptop, once the owner supplies the actual USER@HOST from the Mac mini's settings:

```bash
bash scripts/connect-clean-mini.sh USER@HOST
```

It accepts only a username/hostname or IPv4 target, uses a new owner-only session directory and project-specific known-host file, and leaves existing SSH settings/keys alone. The owner compares the displayed host fingerprint with `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` run on the Mac mini and authenticates directly in Terminal. No SSH key is generated, no password is stored and host-key checking is not disabled. The SSH master expires after an idle hour; the helper prints a command to close it earlier.

Once authenticated, verify chip/OS/user on that connection, then run the [read-only full inventory](../scripts/inventory-package-host.sh) on the target before transferring the app or installing compiler prerequisites. Keep output roots fresh and separate from the earlier validated Mac mini. The same processor model alone does not establish whether this is different physical hardware or a new installation of the earlier machine.

## Remote connector alternative

If direct SSH is unsuitable, the already available Desktop Commander connector can reach a paired machine through its local agent. Its [official setup](https://github.com/desktop-commander/remote-desktop-commander/blob/main/docs/SETUP.md) requires Node18+ and owner pairing approval. That adds test infrastructure to the target, so capture the baseline first and record that installation separately from OpenModelica dependencies. No pairing, Node installation or permission expansion has been performed here.

GUI acceptance still requires an actual target display/session, with owner participation or a separately established computer-use route. SSH/numerical acceptance does not establish visible Documentation, plotting or notarized Gatekeeper acceptance.
