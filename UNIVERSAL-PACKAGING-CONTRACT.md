# Universal package-format and SDK validation contract

This document describes the package-format boundary for the independent
`feature/universal-arch-adapter` branch. It does not change the formal
`main` branch and does not declare any new runtime target supported.

## Architecture ownership

- The Go executable is cross-compiled for a verified Linux ABI.
- The OpenWrt SDK is authoritative for the client IPK `Architecture` field.
  The client package must not set `PKGARCH:=all` or hard-code
  `x86_64`; it inherits the SDK target's `ARCH_PACKAGES` metadata.
- The LuCI package is architecture-independent and retains `PKGARCH:=all`.
- Runtime `uname -m` maps only to a Go build architecture. It is not enough
  to determine an OpenWrt package architecture: target variants such as
  `aarch64_generic`, `aarch64_cortex-a53`, and ARMv7 variants must not be
  collapsed into one package name.
- Package architecture must be confirmed against the selected SDK output and
  the target package manager's configured architecture list. Ambiguous or
  unrecognized combinations must fail closed.

## Package formats

| Target package manager | Required output | Build authority | Current status |
|---|---|---|---|
| opkg | IPK | Matching OpenWrt-family SDK and its package build system | Not yet built/validated by universal CI |
| apk (APKv3) | APKv3 | Matching apk-enabled SDK/build system | Not yet built/validated |

An IPK must never be renamed to `.apk`. An APKv3 must be produced by its
native package tooling and verified with the matching apk tooling. The
universal installer must select only an artifact whose package format,
architecture, firmware identity, and ABI all match a tested compatibility
entry.

## Current repository audit findings

- `package/openrung-client/Makefile` leaves `PKGARCH` unset, which is the
  correct SDK-native architecture policy for the client.
- `package/luci-app-openrung/Makefile` explicitly sets `PKGARCH:=all`;
  preserve this.
- The existing formal `.github/workflows/build.yml` manually assembles an
  x86_64 IPK and is deliberately not reused as a universal package builder.
- The current SDK Makefile references `./files/` while the repository tree
  does not currently contain that directory. Its SDK build path therefore
  needs a separate completeness repair before it can be used as an actual
  SDK packaging entry point.
- The formal x86_64 release workflow remains main-only and unchanged.

## Validation gates before claiming support

1. Build with the exact target SDK and inspect the generated package control
   metadata; client architecture must equal that SDK's target package
   architecture, while LuCI remains `all`.
2. For IPK, install, upgrade, remove, and reinstall with the target opkg.
3. For APKv3, build with native apk tooling, inspect metadata, and install,
   upgrade, remove, and reinstall with the target apk.
4. Verify the binary ELF class, machine, endianness, and required libc/ABI.
5. Test the original service, configuration preservation, DNS path, proxy
   listener at `127.0.0.1:44025`, PassWall guard, TCP/UDP SO_MARK
   `0x4f52`, and reconnect behavior on a real target.
6. Only then add that exact firmware/version/target/ABI/package-manager
   combination to the supported matrix.

Until these gates pass, the compatibility matrix remains experimental.
