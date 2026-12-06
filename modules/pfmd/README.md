> **Part of [PentaFrame 2.0](../../README.md).** This folder was the separate `pentaframe-pfmd` repository.
> The install steps below were written for a different folder layout (`pfmd/`, `config/`, `systemd/`): the files are all in this one folder for now.

# PentaFrame Module Daemon (pfmd)

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-ARM%20Linux-orange)]()
[![Status](https://img.shields.io/badge/status-alpha-red)]()

**pfmd** is the brain of the **PentaFrame** modular computing platform.  
It automatically discovers attached modules, loads drivers, allocates hardware resources, and serves a REST API for GUI and management.

PentaFrame is a pocket-sized computer that snaps together like Lego.  
One device packs 8 built‑in security tools (SDR, RFID, WiFi attacks, BadUSB).  
Stack 32 of them on a bookshelf and you have a LLaMA 405B supercomputer for $14,000.

> **Project status:** Alpha / concept. We are building the developer community and looking for early contributors.

## What pfmd v0.1 does

- 🔍 Auto‑detects modules via I2C EEPROM (AT24C02) with the `PFM1` magic signature
- ⚡ Hot‑plug support (Hall‑effect sensor – reserved)
- 🔌 Manages power to individual stack slots (PWR_EN)
- 📊 REST API for GUI: `/api/v1/status`, `/api/v1/scan`
- 🧩 Pluggable detector architecture – I2C, SPI, USB (future)
- 📋 Resource allocation (SPI CS, UART, I2C channels) to avoid conflicts

## Quick start

### Requirements
- Raspberry Pi OS / Armbian (any ARM Linux with I2C)
- Python 3.7+
- I2C enabled (`sudo raspi-config`)

### Installation
bash
git clone https://github.com/sergmudrea/pentaframe-pfmd.git
cd pentaframe-pfmd

sudo apt update && sudo apt install -y python3-pip i2c-tools
pip3 install -r requirements.txt

sudo mkdir -p /opt/pfmd /etc/pfmd
sudo cp pfmd/*.py /opt/pfmd/
sudo cp config/*.yaml /etc/pfmd/

sudo cp systemd/pfmd.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable pfmd
sudo systemctl start pfmd

Verify
bash

sudo systemctl status pfmd
curl http://localhost:8080/api/v1/status

Architecture

See docs/ARCHITECTURE.md for details.

    pfmd.py — main daemon (polling loop, event handling, integration)

    module_detector.py — detectors (I2C, composite)

    module_manager.py — state management, driver loading

    api_server.py — aiohttp REST API

    stack_manager.py — (stub) detects module position in the chain

    power_control.py — GPIO‑based power control per slot

    resource_allocator.py — assigns SPI CS, UART, I2C channels

Standards

    Module connector: PentaFrame Module Connector PMC‑128 (8×4 + 8×8 + 8×4 = 128 pins)

    EEPROM format: docs/EEPROM_FORMAT.md

    Platform spec: docs/PMC128_SPEC.md

Contributing

We welcome contributions! Please read CONTRIBUTING.md.

    Beginners: adding new module drivers, improving docs.

    Advanced: GUI development, Zeek/Suricata integration, SPI/USB detectors.

Roadmap

    Basic I2C detector & manager

    SPI/USB detectors

    Hall‑effect sensor support for hot‑plug

    Full stack position detector (PMC‑128 pass‑through)

    Web GUI

    DragonOS / Kali integration

    Industrial Compute Module support

Author & License

Created by Serghei Mudrea (@sergmudrea)
Licensed under Apache 2.0 – free to use and modify.

PentaFrame – One device. Infinite capability.
