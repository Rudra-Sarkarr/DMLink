# ⚡ DMLink - Discord Direct Message & Broadcast Bot

<p align="left">
  <a href="https://discordpy.readthedocs.io/"><img src="https://img.shields.io/badge/discord.py-v2.0+-blue.svg" alt="discord.py" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-%3E%3D%203.9-green.svg" alt="Python" /></a>
  <a href="https://www.nexahostings.in"><img src="https://img.shields.io/badge/Powered%20By-NexaHostings-FF6B6B?style=flat-square&logo=rocket" alt="Powered By NexaHostings" /></a>
  <a href="https://discord.gg/tjwNTGwm8k"><img src="https://img.shields.io/badge/Discord-Join%20NexaHostings-5865F2?style=flat-square&logo=discord&logoColor=white" alt="Join Discord" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-purple.svg" alt="License" /></a>
</p>

> **Developed by [Rudra Sarkar (@Rudra-Sarkarr)](https://github.com/Rudra-Sarkarr) • [DMLink Project](https://github.com/Rudra-Sarkarr/DMLink)**

A powerful, high-performance **Discord Slash & Prefix Command Bot** built for secure direct messaging, mass announcements, guild lockdown, and private whitelist administration.

---

## Description

**DMLink** is a streamlined Discord automation bot developed with `discord.py` v2. It allows server administrators and whitelisted staff members to easily communicate with members through individual direct messages or bulk broadcast announcements with built-in rate-limiting and status filters (`all`, `online`, `offline`). Featuring a server lock mechanism and an isolated whitelist security layer, DMLink ensures all operations remain private and strictly controlled within authorized servers.

---

## ⚡ 1-Click Installation (Quick Start)

### 🪟 Windows (Command Prompt / CMD)
Double-click `install.bat` or run in CMD:
```cmd
install.bat
```

### 🐧 Linux / Ubuntu / Debian
Run the automated shell installer in terminal:
```bash
chmod +x install.sh
./install.sh
```

### 🍎 macOS
Run in Terminal:
```bash
chmod +x install.sh
./install.sh
```

---

## Getting Started (Manual Setup)

### Dependencies

* **Operating System**: Windows 10/11, Linux (Ubuntu/Debian/CentOS/Arch), or macOS
* **Python**: Version `3.9` or higher
* **Required Libraries**:
  * `discord.py >= 2.3.0`
  * `python-dotenv >= 1.0.0`
* **Discord Bot Permissions**:
  * `Server Members Intent` enabled in [Discord Developer Portal](https://discord.com/developers/applications)
  * `Message Content Intent` enabled
  * `Send Messages`, `Embed Links`, `Create Instant Invite` permissions

---

### Installing

1. **Clone or download the repository**:
   ```bash
   git clone https://github.com/Rudra-Sarkarr/DMLink.git
   cd DMLink
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Copy `.env.example` to create your local `.env` file:
   ```bash
   cp .env.example .env
   ```

   Open `.env` and fill in your credentials:
   ```env
   # DISCORD BOT CONFIGURATION
   DISCORD_BOT_TOKEN=your_discord_bot_token_here
   ALLOWED_GUILD_ID=your_discord_server_guild_id_here
   ADMIN_USER_ID=your_discord_user_id_here
   ```

---

### Executing program

1. Run the bot script using Python:
   ```bash
   python bot.py
   ```
2. Check terminal output to confirm slash command synchronization and connection:
   ```text
   ==================================================
   🚀 DMLink Discord Bot Online!
   👑 Created by: Rudra Sarkar (@Rudra-Sarkarr)
   🔒 Locked to Server ID: 123456789012345678
   🤖 Bot User: DMLink#0000 (ID: 987654321098765432)
   👥 Initial Whitelisted Users: 1
   ==================================================
   ⚡ Synced 9 Slash Commands globally!
   ```
3. Use slash commands (`/help`, `/cmd`) inside your authorized Discord server.

---

## Commands & Usage

| Command | Category | Description |
| :--- | :--- | :--- |
| `/dm @user <message>` | Direct Message | Send a direct message to a specific server member |
| `/dmall <cooldown> <target> <message>` | Mass Broadcast | Broadcast direct message to server members (`all`, `on`, `off`) with adjustable delay (0–3s) |
| `/wl @user` | Whitelist | Add a member to the bot's authorized whitelist (Admin only) |
| `/unwl @user` | Whitelist | Remove a member from the whitelist (Admin only) |
| `/ping` | Utility | Check live bot response latency in milliseconds |
| `/cmd` | Utility | Display full interactive commands panel |
| `/help` | Utility | Display command usage instructions |
| `/servers` | Utility | View list of servers where the bot is currently joined |
| `/get <server_id>` | Utility | Generate a single-use instant invite link for a server |

> [!NOTE]
> All commands are accessible via **Slash Commands** (`/`) and **Prefix Commands** (`/<command>`).

---

## Help

### Common Issues & Troubleshooting

* **Bot cannot find members / DMall targets 0 users:**
  * Ensure **Server Members Intent** is toggled ON under the **Bot** tab in the [Discord Developer Portal](https://discord.com/developers/applications).
* **"Cannot DM user" / Failures in broadcast:**
  * The recipient user may have direct messages disabled from server members or has blocked the bot.
* **"You are not authorized to use this bot":**
  * Your Discord user ID must be in `wl.txt` or match `ADMIN_USER_ID` in `.env`.
* **"This bot only operates inside Server ID":**
  * Check that `ALLOWED_GUILD_ID` in `.env` matches your Discord Guild ID. Set to `0` to remove server lockdown.

To display in-chat helper info at any time:
```text
/help
```

---

## Authors

* **Rudra Sarkar** — [@Rudra-Sarkarr](https://github.com/Rudra-Sarkarr)

---

## Version History

* **1.0.0**
  * Initial Release of **DMLink**
  * One-click automated setup scripts for Windows (`install.bat`), Linux/Ubuntu (`install.sh`), and macOS
  * Slash and prefix command architecture
  * Mass DM broadcasting with status filters (`all`, `online`, `offline`) and rate-limiting
  * Server lockdown and file-backed whitelist access control system
  * Auto-refreshing presence status and latency tracking

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

* [discord.py](https://github.com/Rapptz/discord.py)
* [python-dotenv](https://github.com/theskumar/python-dotenv)
* [PurpleBooth / README-Template](https://gist.github.com/PurpleBooth/109311bb0361f32d87a2)

---

<div align="center">
  <sub>⚡ <b>DMLink Discord Bot</b> — Designed & Developed with ❤️ by <a href="https://github.com/Rudra-Sarkarr">Rudra Sarkar</a>.</sub>
</div>
