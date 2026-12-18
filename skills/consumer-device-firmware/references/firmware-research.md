# Firmware research

Analyze vendor firmware as data. Nothing in this workflow executes firmware
code, installs a package, or writes to the device.

## Acquire

- Download from the vendor's official page for the exact model, and record the
  page, the download URL, the size, and the SHA-256 of the archive.
- Record the device's own model and firmware strings from its settings screen
  or API, and confirm the vendor page lists that model and version.
- Keep firmware archives, extracted payloads, and captures in an ignored or
  private directory. Vendor licenses rarely permit redistribution.

## Unpack read-only

- Treat archives as untrusted input. Unpack into a fresh directory, refuse
  absolute paths and `..`, cap member sizes, and run Python with `-I`.
- Check archive member CRCs, hash every member and every extracted record, and
  keep an offset manifest so findings can be traced back to bytes.
- Parse container formats with a small script that validates each header and
  size before slicing, and stops at the first record that does not fit. Report
  any trailing bytes.
- Signature scanners such as binwalk report false positives in compressed or
  encrypted data. Validate each hit (decompress it, parse the filesystem) and
  record failures alongside successes.

## Interpret carefully

- High entropy is consistent with compression or encryption. It proves neither.
- A signature-shaped blob does not prove the package is signed or that the
  device enforces signatures. Enforcement is unknown until the updater that
  checks it has been recovered and read.
- Separate what was parsed from what was inferred. Write findings to a
  structured file with the evidence for each claim and the open questions.

## Observe update traffic

Prefer passive observation:

1. Read-only views first: DNS query logs and connection tracking for the
   device's address.
2. If a firewall exception is needed, make it exact (source, destination,
   protocol, port), insert it non-persistently, check that the interface and
   addresses match what was inspected before changing anything, and keep a
   matching removal script. Get approval to apply it.
3. For packet capture on a router, build a static binary for its architecture,
   test the filter offline, pin its digest, upload it to a private temporary
   directory, bound the capture by time and packet count, and remove it on
   exit. Use strict SSH host keys; stop if the key is unknown.
4. Ask the owner to perform the device action (power on, check for updates)
   during the capture window, and record what the device reported.

Do not rewrite DNS, intercept TLS, serve modified update packages, or point a
device at a substitute update server without explicit approval for that step.
Each of those can install firmware the device cannot recover from.
