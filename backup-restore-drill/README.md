# Backup and restore drill

This exercise checks whether a configuration snapshot can be recovered. Run it in **Git Bash** on Windows, or Bash on Linux, with `tar`, `sha256sum`, `mktemp`, and `diff` available.

```bash
bash drill.sh
bash drill.sh --simulate-damage
echo $?
bash test_drill.sh
```

1. The script creates an archive of the included [sample files](sample/) in a fresh temporary directory.
2. It records a checksum. The optional damage flag changes only the temporary copy.
3. If the checksum matches, the script extracts the archive to an empty directory and uses `diff -qr` to compare the original and restored trees.
4. It removes the temporary directory on exit. The source remains untouched.

The ordinary run prints `PASS: restored files match the originals.` The simulated fault prints `STOP: snapshot changed. Nothing was extracted.` and exits with status 1. Both outcomes are deliberate. The test script also checks for source changes and leftover temporary files.

## What this proves

The checksum detects a change after the snapshot was made. The directory comparison independently checks that names and file contents survive restoration. This drill does not retain backups, verify ownership or permissions, or measure a production recovery time. Only run it with trusted local sample files.

## Practice

Create a new file under `sample/config/`, run the drill again, and confirm it passes. Explain why a successful archive command alone would not prove that a restore works.
