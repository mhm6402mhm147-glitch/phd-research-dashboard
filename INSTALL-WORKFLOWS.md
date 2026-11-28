# GitHub Actions setup

Target repository is `mhm6402mhm147-glitch/phd-research-dashboard`. Extract the
React and Flet ZIPs at the repository root so both project folders are siblings.
Extract this ZIP at the same root so the two YAML files land in
`.github/workflows/`. Commit the source folders and workflows together.

| Workflow | Result |
| --- | --- |
| Verify Research Dashboard | Installs the project dependencies, runs the React production build, and verifies the Flet source compiles and imports |
| Build Research Dashboard Android APK | Builds an APK from the Flet app and uploads it as the `phd-research-dashboard-android` artifact |

A push to `main` with relevant changes triggers the workflows. You can also
start either workflow from the repository's Actions tab.

The Android workflow uses the Flet development signature on hosted runners.
Use it for testing. Before distributing repeat updates to devices, configure
a persistent Android signing key. Android requires the same signing identity
for in-place updates that retain local workspace data.

During normal Android use, the Flet app writes its JSON workspace to the
app-private data directory. After CSV export, **Share CSV** opens the Android
share sheet so you can save or send the file from the device.
