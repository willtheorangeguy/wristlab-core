"""Render the eight standalone WristLab watch app READMEs."""
from pathlib import Path

APPS = {
    "adsb": (
        "Track nearby aircraft from your ADS-B receiver on a Garmin watch.",
        "Find the closest, highest or fastest aircraft.",
        "Open a flight for altitude, speed, track and squawk.",
        "Check messages per minute or opt in to aircraft type and registration lookups through adsbdb.",
    ),
    "home-assistant": (
        "Check Home Assistant devices and room conditions from your Garmin watch.",
        "Compare current power draw in watts with energy used today in kWh.",
        "Check switch and light states and find unavailable devices.",
        "View indoor and outdoor temperature and humidity through the [optional feed](https://williamvdg.me/wristlab-gateway/feed/).",
    ),
    "ollama": (
        "Monitor Ollama models and GPU activity from your Garmin watch.",
        "Browse installed models and see which ones are loaded.",
        "Compare disk size, quantisation and GPU memory use for individual models.",
        "Track GPU temperature, tokens per second and model loads over the last hour.",
    ),
    "pbs": (
        "Check Proxmox Backup Server snapshots and start guest backups from your Garmin watch.",
        "Find overdue guests or sort backups by age.",
        "Check the datastore, guest ID, last verification and available storage.",
        "Start a backup with a [per-guest grant](https://williamvdg.me/garmin-pbs/usage/#guest-controls) and follow its task status.",
    ),
    "prometheus": (
        "Investigate Prometheus alerts and failed scrapes from your Garmin watch.",
        "See the percentage of responding targets per job and open the list of failures.",
        "Read firing alert summaries and severity levels.",
        "Graph custom PromQL queries and check database size and sample rate.",
    ),
    "proxmox": (
        "Monitor Proxmox VE hosts and manage guests from your Garmin watch.",
        "Browse hosts, virtual machines and LXC containers.",
        "Compare CPU, memory and disk history and check guest uptime.",
        "Start, gracefully shut down or reboot a guest with a [per-guest grant](https://williamvdg.me/garmin-proxmox/usage/#guest-controls).",
    ),
    "unifi": (
        "Check UniFi devices and connected clients from your Garmin watch.",
        "Inspect device uptime, memory use and PoE power by port.",
        "Find wireless clients by access point and check signal strength.",
        "Compare LAN throughput with the busiest clients over the last five minutes.",
    ),
    "uptime-kuma": (
        "Check Uptime Kuma outages and response times from your Garmin watch.",
        "Find services that are down and compare readings across monitor instances.",
        "Graph response times and check uptime and recent status changes.",
        "Find certificates with 14 days or less remaining.",
    ),
}


def render(repo, label):
    slug = repo.name.removeprefix("garmin-")
    tag, *features = APPS[slug]
    name = "WL" + label
    title = "WristLab " + ("ADS-B" if slug == "adsb" else label)
    owner = "willtheorangeguy"
    project = f"{owner}/{repo.name}"
    github = f"https://github.com/{project}"
    site = f"https://williamvdg.me/{repo.name}/"
    sections = ("Key Features", "Installation", "Usage", "Documentation", "Support", "Contributing", "License")
    nav = " •\n  ".join(f'<a href="#{s.lower().replace(" ", "-")}">{s}</a>' for s in sections)
    badges = []
    for metric, alt in [("issues", "Issues"), ("issues-pr", "Pull requests"),
                        ("license", "License"), ("v/release", "Release")]:
        badges.append(f'<img alt="{alt}" src="https://img.shields.io/github/{metric}/{project}">')
    for workflow in sorted((repo / ".github/workflows").glob("*.yml")):
        url = f"{github}/actions/workflows/{workflow.name}"
        badges.append(f'<a href="{url}"><img alt="{workflow.stem}" src="{url}/badge.svg"></a>')
    badges.append(f'<a href="{site}"><img alt="Documentation" src="https://img.shields.io/badge/docs-online-c33207"></a>')
    badge_block = "\n  ".join(badges)
    feature_list = "\n".join(f"- {item}" for item in features)
    preview = f'<p align="center"><img src="preview.png" width="300" alt="{title} simulator preview"></p>\n' if (repo / "preview.png").exists() else ""
    return f"""<!-- Logo -->
<h1 align="center">
  <img src="logo.png" width="96" alt=""><br>
  {title}
</h1>

<!-- Tagline -->
<h4 align="center">{tag}</h4>

<!-- Badges -->
<div align="center">
  {badge_block}
</div>

<!-- Nav -->
<p align="center">
  {nav}
</p>

{title} is a Connect IQ app for Garmin watches. It connects to your self-hosted [WristLab Gateway](https://williamvdg.me/wristlab-gateway/) through Garmin Connect.

{preview}
## Key Features

{feature_list}

## Installation

1. [Set up WristLab Gateway v2](https://williamvdg.me/wristlab-gateway/getting-started/) and issue a token for `{slug}`.
2. Download **{name}-Setup.zip** from the [latest release]({github}/releases/latest). Extract it and use `COMPATIBILITY.md` to find your watch model.
3. Copy `{name}.prg` to `GARMIN/APPS`. Keep the filename unchanged and disconnect the watch so it registers the app.
4. On Windows with Java and the Connect IQ SDK installed, run `Configure {name}.cmd` from the extracted kit. Enter the gateway HTTPS URL and token. The example SET file contains dummy credentials.
5. Reconnect the watch, copy the generated `{name}.SET` to `GARMIN/APPS/SETTINGS` and disconnect. Delete the local SET file.

For a Connect IQ Store installation, enter the same URL and token in the app settings.

## Usage

| Action | Touch | Buttons |
| --- | --- | --- |
| Scroll | Swipe up or down | UP or DOWN |
| Open a row | Tap the row | START |
| Go back | Swipe right | BACK |
| Refresh | Tap the list footer | Hold UP and choose Refresh |

Hold UP to manage favourites, open available graphs or check the connection. Check the timestamp before relying on cached readings. Background refresh timing depends on the watch.

## Documentation

[Full documentation]({site}) · [Compatibility]({site}compatibility/) · [Configuration]({site}configuration/) · [Usage]({site}usage/) · [Troubleshooting]({site}troubleshooting/) · [Privacy](PRIVACY.md)

## Support

[Open an issue]({github}/issues/new) with the watch model, firmware and app version. Remove tokens, private hostnames and generated settings before sharing logs.

## Contributing

See the [development guide]({site}development/), [Contributing Guide](https://github.com/{owner}/.github/blob/main/CONTRIBUTING.md) and [Code of Conduct](https://github.com/{owner}/.github/blob/main/CODE_OF_CONDUCT.md).

<details>
<summary>Build and release instructions</summary>

Install Java, Python 3, Connect IQ SDK 9.2 and your device profile. Run `python scripts/ciq.py sideload --key path/to/key.der`. Copy `build/{name}-settings.json` beside the launcher in `scripts/sideload-settings` and use `build/{name}.prg` for the installation steps above.

Publish a tag matching the manifest version. The release workflow builds all profiles with a temporary development key, groups identical signed binaries and uploads the PRGs, setup kit, example settings, IQ package and SHA-256 checksums. Rerun **Build Connect IQ release** with the same tag to recover a failed build. Use a persistent private signing key for Store submissions.

To refresh encrypted device profiles, authenticate GitHub CLI and run `python scripts/profiles.py PATH_TO_CONNECTIQ {project}` with the directory containing the SDK Manager's Devices folder. Keep `scripts/devices.json` aligned with the manifest.

</details>

## License

[MIT License](LICENSE)
"""


if __name__ == "__main__":
    for slug in APPS:
        repo = Path(__file__).resolve().parents[1] / ("garmin-" + slug)
        launcher, = (repo / "scripts/sideload-settings").glob("Configure WL*.cmd")
        label = launcher.stem.removeprefix("Configure WL")
        (repo / "README.md").write_text(render(repo, label), encoding="utf-8")
