# Security Policy

## Supported versions

Only the latest release receives fixes.

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Email **tinhtd.info@gmail.com** with a description and steps to reproduce, or use GitHub's [private vulnerability reporting](https://github.com/leotrinh/phone-2-webcam/security/advisories/new). You will get a reply within 7 days.

## Scope notes

- The app talks to the phone only through adb on `127.0.0.1` (a local port forward); it opens no network listener reachable from other machines.
- USB debugging gives a connected computer full control of the phone. Only authorize computers you trust, and turn USB debugging off when you no longer need it.
