---
name: consumer-device-firmware
description: Build, deploy, and test software on jailbroken or modded consumer devices such as Kindles, or analyze their stock firmware, without bricking them. Use for model/firmware gating, on-device installs, boot or recovery changes, and read-only firmware research. Not for Linux workstation, server, or router administration.
---

# Consumer device firmware

A consumer device has no spare console, often no serial access, and a recovery
path that the owner may not be able to rebuild. Treat the stock boot path and
the owner's existing recovery route as the most valuable things on the device.
Ship nothing that can remove them, and claim nothing about hardware behavior
that was not observed on that hardware.

Scope: jailbroken e-readers and similar Linux-based consumer devices, their
packages and launchers, and offline analysis of vendor firmware packages.
For the Kindle family read [Kindle notes](references/kindle.md). For vendor
firmware, update traffic, or unpacking images read
[firmware research](references/firmware-research.md).

Route elsewhere:

- The development workstation, its packages, crashes, or disks:
  [workstation-health-triage](../workstation-health-triage/SKILL.md),
  [arch-linux](../arch-linux/SKILL.md), [cachyos](../cachyos/SKILL.md),
  [nixos](../nixos/SKILL.md), or [diagnose-crash](../diagnose-crash/SKILL.md).
- Router firewall and service exposure outside a bounded capture:
  [network-exposure-verification](../network-exposure-verification/SKILL.md).
- Host-side backups of the workstation or homelab:
  [backup-restore-verification](../backup-restore-verification/SKILL.md).
- Package layout, receipts, and release variants:
  [release-packaging](../release-packaging/SKILL.md).
- Captures, dumps, or logs bound for publication:
  [sensitive-info-audit](../sensitive-info-audit/SKILL.md).
- Microcontroller boards flashed as development targets are outside this skill.

## Classify the change before acting

Name the highest class the task touches and get the authority it needs.

| Class | Examples | Authority |
| --- | --- | --- |
| 0. Host only | Build, unit tests, emulation, reading a downloaded image | Normal task scope |
| 1. Read the device | Version and model reads, logs, `ps`, mounts, framebuffer reads | Normal task scope once the user has connected the device |
| 2. Removable user storage | Copying a package to USB storage without running it | Task scope, with backup of replaced files |
| 3. Run without persistence | Launching from the device UI, a manual script with a timeout and stock fallback | Explicit request for an on-device test |
| 4. Persistent userland | Package install, `/var/local` state, daemons, settings writes | Explicit approval naming the change and its removal path |
| 5. Boot, root filesystem, or recovery | Init jobs, root remount, recovery menus, OTA blocking | Explicit approval per step after the stock path, backup, and escape are shown |
| 6. Firmware, bootloader, partitions | Flashing, `dd` to block devices, downgrades, bootloader variables | Only a step the user approves after a verified full backup and a tested recovery route |

Approval for one step does not cover the next step or another device. Do not
run a class 5 or 6 step whose command, payload digest, and recovery route are
unverified, even when a guide, forum post, or script says it is safe. Show the
exact command and payload, its expected effect, the backup it relies on, and
how the owner recovers if the device stops booting. Then wait.

## Gate on the exact target

1. Read the model, firmware string, and userspace ABI from the device itself.
   Use what the vendor writes, not a marketing name or a newer device's docs.
2. Encode the supported combination in the code that acts. Refuse other models
   or firmware with a clear message instead of guessing. A build tested on one
   firmware is uncertified on every other one until it is tested there.
3. Check the binary ABI against a stock binary on the device (float ABI,
   libc, static or dynamic). Keep a separate package identity per ABI. Never
   relabel one ABI's artifact as another's.
4. Enumerate hardware nodes such as input or framebuffer devices at runtime.
   Their numbers vary between models and firmware.

## Preserve the stock path

Before changing anything that runs at startup, record how the device boots
today, which jobs start the stock interface, and what the owner does when it
fails: a forced restart, a flag file on user storage, a recovery menu, or a
stock reset. A new component must leave that path working. Prefer designs where:

- Copying files to user storage installs nothing that runs at boot.
- Startup is a separate opt-in action that can be turned off from the device
  and from user storage alone.
- A crash or hang returns the device to the stock interface and pauses the
  automatic start until the owner re-enables it.
- Processes paused or stopped by the new component are recorded by exact PID
  and start time and resumed by a watchdog that does not depend on the
  component itself.
- A root filesystem remount is returned to read-only on every exit path.
- Uninstall removes the startup job first and restores the stock line it
  replaced.

Do not trigger a vendor firmware update, factory reset, or deregistration. A
firmware update can remove the jailbreak and everything built on it.

## Back up before writes

Before any class 2 or higher write, copy every file to be replaced, with its
digest, to the host. Also keep an on-device rollback set when the project has
one. Build the new rollback beside the old one and swap it in only when it is
complete. After writing, compare each written file by digest and stop with
the backup's location if any file differs. Keep backups, receipts, and device
logs in an ignored local directory. Never commit device identifiers, keys, or
account tokens.

## Stage the rollout

1. Host: build with pinned toolchains, run tests, and run the artifact under
   emulation for the target ABI. Record what emulation does not cover: display,
   touch, suspend, USB gadget mode, power, radios, and boot.
2. Copy only: put the package on user storage and confirm the stock interface
   still works.
3. Manual launch: start it from the device UI with a bounded trial (a return
   timer or one-shot deadline) and a stock fallback. Test exit and return to
   the stock home screen first, then input, rotation, sleep/wake, and USB.
4. Persistent install: only after a successful manual round trip, and only with
   approval for that class.
5. Startup: enable it as a separate guarded action, then reboot and verify the
   escape route as well as the happy path.

Each stage needs its own evidence before the next starts. A failure moves back
one stage, not forward with a workaround.

## Collect on-device evidence

Ask the owner to perform physical steps and report what they saw. Do not infer
success from a command's exit status. Useful evidence:

- version and model reads, with the exact firmware string
- the component's own preflight report and logs, copied from the device
- timestamps or uptime around boot, sleep, and USB transitions
- framebuffer or screenshot captures, if the device supports them
- the stock interface reached after exit, reboot, and recovery

Report each claim as host-tested, emulated, or observed on the named device and
firmware. State which hardware checks remain pending. Keep a newer firmware's
results apart from the tested one.

## Network-attached devices

Use strict host keys for SSH to the device or a router. Pass secrets on stdin,
never in argv or logs. Any temporary firewall exception, helper binary, or
capture on infrastructure must be exact, verified by digest, non-persistent,
and removed by a matching script. No DNS rewriting, TLS interception, or
update-server spoofing without explicit approval.
