# RoboSats Telegram Bot

A Python-based Telegram bot using `python-telegram-bot` (v20+) that interfaces with the RoboSats API to automate peer-to-peer trading. All outgoing requests to the RoboSats API are securely routed through a local Tor SOCKS5 proxy to maintain anonymity and privacy.

## Prerequisites

- Python 3.10+
- `uv` for package management
- A running Tor daemon (local SOCKS5 proxy at `127.0.0.1:9050`)
- A Telegram Bot Token from [@BotFather](https://t.me/botfather)

## Setup and Installation

1. **Clone the repository** (or navigate to this directory).
2. **Install dependencies** using `uv`:

```bash
uv venv
source .venv/bin/activate
uv pip install -e .
```

3. **Configure Environment Variables**:
Copy the `.env.example` file to `.env` and fill in your details:

```bash
cp .env.example .env
```

Ensure `TELEGRAM_BOT_TOKEN` is set, and configure `TOR_PROXY_URL` and `ROBOSATS_ONION_URL` appropriately. You can also specify an existing `ROBOT_TOKEN` if you have one.

## Running the Bot

Run the main application using `uv run`:

```bash
uv run python main.py
```
