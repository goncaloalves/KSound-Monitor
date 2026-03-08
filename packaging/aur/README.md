# AUR Submission Notes

This directory contains the files you would publish to the AUR repository for `ksound-monitor`.

## Files to include in the AUR repo

- `PKGBUILD`
- `.SRCINFO`

## How to publish

```bash
git clone ssh://aur@aur.archlinux.org/ksound-monitor.git
cd ksound-monitor
cp /path/to/KSound-Monitor/packaging/aur/PKGBUILD .
cp /path/to/KSound-Monitor/packaging/aur/.SRCINFO .
git add PKGBUILD .SRCINFO
git commit -m "Initial import"
git push
```

## Updating for a new release

1. Create a new GitHub release tarball first
2. Update `pkgver` and `sha256sums` in `PKGBUILD`
3. Regenerate `.SRCINFO` with:

```bash
makepkg --printsrcinfo > .SRCINFO
```

4. Commit and push the changes to the AUR repo

## Notes

- The source tarball URL is pinned to GitHub release assets instead of tag archives for better stability
- `python-pyside6` and `libpulse` are runtime dependencies
- The systemd user service is shipped as a packaged resource, but KDE autostart is the default path for most users
