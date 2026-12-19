# Kindle notes

These notes come from work on jailbroken Kindles. Verify each one on the
connected device and firmware before relying on it. Lab126 changes job names,
paths, and the userspace ABI between releases.

## Identify the device

- Firmware: read `/etc/prettyversion.txt` (for example `Kindle 5.16.2.1.1 ...`)
  and match the whole version, not a prefix of it. `/etc/version.txt` has the
  build number.
- Model: the serial number in `/proc/usid` begins with a device code. Map codes
  through a maintained table; do not infer a model from screen size.
- ABI: older firmware runs an ARMv7 soft-float userspace (`kindlepw2` in
  koxtoolchain), and later firmware runs hard-float (`kindlehf`). Check a stock
  binary with `file` or `readelf -A` on the device or a copy of it. Static musl
  builds avoid depending on the device's libc. A KPM package for one ABI needs
  its own package ID.
- Input and display: enumerate `/dev/input/event*` by name. One Oasis reported
  its touchscreen at `event10`, past a backend that scanned only 0 through 9.
  Read framebuffer geometry, bit depth, and rotation from the device.

## Storage and mounts

- `/mnt/us` is the user store, exported as USB storage. While it is exported,
  the device cannot read it: block storage-backed actions, keep runtime files in
  RAM, and do not unplug during a write.
- The root filesystem is read-only. `mntroot rw` and `mntroot ro` change it.
  Pair them in a trap so every exit path restores read-only, and verify the
  mount state afterward from `/proc/mounts`.
- `/var/local` persists across reboots and suits protected state. `/var/tmp`
  and `/tmp` are RAM. Root-owned folders under shared RAM paths need link-safe
  creation.

## Startup and the stock path

- Startup is managed by upstart jobs in `/etc/upstart/*.conf`. Record which job
  starts the stock framework and its start conditions before adding a job.
- On inspected firmware, the GUI job counts failed boots and changes device
  state after a small limit. A new component should stop or pause the
  framework, never make its start fail.
- On inspected firmware, the framework job skips its own start when
  `/mnt/us/DONT_START_FRAMEWORK` exists. Treat such switches as stock behavior
  to preserve, not a mechanism to rely on without testing.
- Run a new startup job after the stock framework, without respawn, behind a
  guard that waits for stock home readiness, runs the component's preflight,
  and pauses itself after a crash.
- Give the owner an escape that works with only USB storage: a flag file in the
  user-store root that keeps the next boot stock. Document it beside the
  install action.
- The physical escape is a long press on the power button to force a restart.
  It helps only if the stock boot path still works.
- Recovery boot menus (such as Jobman Recovery) hold the framework start at
  boot. Replacing one is a class 5 change. Keep the existing one installed until
  the replacement has reached the stock home screen at least once.

## Launching from the stock interface

- Library entries are scripts in `documents/` and KUAL extensions. They run as
  root; start them with a cleaned environment and a fixed umask.
- Launchers that take the screen usually pause the window manager (`awesome`)
  and related processes. Record each PID and start time, resume only what you
  paused, and run a watchdog that restores them after a hang.
- Return to the stock home screen through the framework's registered
  mechanism (for example an `lipc` request) and verify that the home screen,
  library, and a purchased book open.
- Sleep, the cover sensor, Wi-Fi resume, and USB export behave differently when
  the framework is stopped. Test each on the device.

## Updates and jailbreak state

- An Amazon OTA update can remove the jailbreak. Show the OTA blocking state in
  diagnostics; do not change it as a side effect of another task.
- Jailbreak methods depend on the exact firmware. Downgrades require an
  existing jailbreak. Both are class 6 changes.
- KPM owns its package database. Install through KPM rather than writing its
  database, and keep installed version records truthful.

## Emulation boundary

QEMU user-mode emulation can run a self-test, check ELF ABI and static linking,
and exercise package install, upgrade, and removal in a disposable user store.
It does not cover e-ink refresh, touch, rotation, suspend, USB gadget mode,
Wi-Fi, or boot. Those claims need the device.
