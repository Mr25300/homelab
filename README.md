# Overview
This project is a personal homelab containing detailed configuration files and scripts for self-hosting cloud storage, media management, automated backups, privacy-focused routing, game servers and more through Docker Compose.

# Production Setup
The configuration is lightweight and OS-agnostic, however the homelab's current production setup details are as follows:
- **Hardware & OS**: The homelab runs on a self-built headless Debian server, with all work and maintenance done through SSH.
- **Data**: A hard drive is mounted to `/data/storage` in which all media is stored and important, long-term Docker volumes are bind mounted in.
- **Networking**: The server is accessed locally via its local subnet IP and remotely via Tailscale, with the DNS server set up with split-horizon resolution to map custom addresses to the right IP depending on whether the server is accessed through LAN or Tailscale.

# Services
| Category | Service Stack | Purpose | Access |
| :--- | :--- | :--- | :--- |
| DNS | Technitium | Create private DNS records for accessing homelab services and block malicious and/or unwanted sites| Port 53 |
| Reverse Proxy | Caddy | Route addresses to services and automatically handle SSL certificates for HTTPS | Port 80 / 443 |
| Backups | Borgmatic | Automatically back up state data, configuration files, and databases of other services to local and remote (BorgBase) Borg repositories | SSH |
| Monitoring | Uptime Kuma, Beszel | Monitor service uptime with Uptime Kuma, alongside CPU, GPU, memory, and disk usage with Beszel, with automated event alerts (i.e. when a service is unreachable) | Through Caddy |
| Password Manager | Vaultwarden | Host password manager server accessible through Bitwarden browser extension and mobile app | Through Caddy |
| Cloud Storage | Nextcloud, Paperless, Immich | Host files, office, calendar and contacts with Nextcloud, automatically organize archival documents with Paperless, and store and process photos and videos with Immich | Through Caddy |
| Search Engine | SearXNG | Query and filter results from Google, DuckDuckGo, etc. anonymously | Through Caddy |
| Torrenting | Gluetun, qBittorrent | Torrent behind Mullvad VPN using Gluetun to hide IP from peers in torrent swarms | Through Caddy |
| Media Acquisition | Radarr, Sonarr, Lidarr, Chaptarr, Prowlarr | Automatically index, monitor and download (with a torrenting client) movies, TV, music and books | Through Caddy |
| Media Playing | Jellyfin, Audiobookshelf | Add media libraries for movies, TV and music in Jellyfin, and for books and podcasts in Audiobookshelf to be played/read with progress tracking and separate user accounts | Through Caddy |
| Minecraft | Minecraft Server, mc-router | Access Minecraft servers through mc-router with automatic startup and shutdown | Port 25565 |
| Terraria | Terraria Server, terraria-bot | Start, stop, and view statuses of Terraria servers through a Discord bot and access them through distinct ports | Port 7777, 7778 |

**Note**: All services in the repository that are not mentioned above are either not fully set up or are no longer used and not yet removed.

# Deployment & Maintenance
All services are deployed and managed via Docker Compose with a `docker-compose.yml` file.

The environment variables necessary for each service are documented either directly or as comments in its `docker-compose.yml` file.

To update or spin up a service:
```bash
cd /path/to/service/folder

sudo docker compose pull # Pull/update images
sudo docker compose up -d # Deploy/re-deploy containers
```

To update all services:
```bash
cd /path/to/homelab/folder

sudo ./scripts/update-all.sh
```
