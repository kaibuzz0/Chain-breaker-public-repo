# 📜 Chain-Breaker Scripture Vault

**A Distributed, Quantum-Resistant Archive for Sacred Texts**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

---

## 🎯 What is Chain-Breaker?

Chain-Breaker is a **distributed scripture preservation system** that:

- 📚 Stores biblical, apocryphal, and ancient texts
- 🔐 Protects them with quantum-resistant E8 cryptography
- 🌐 Distributes across a peer-to-peer network
- ♻️ Maintains 5x redundancy (5 copies of every file)

---

## 🚀 Quick Start

### Read a passage offline

With Python 3.11 or later, run this command from the public checkout to open the bundled reading-room example.

```sh
python passage_reader.py show reading-room:1
```

The sample is original fictional prose for testing. The reader shows the edition, source, rights and passage boundary alongside the text. It runs offline using the Python standard library. See the [offline reader guide](USAGE_GUIDE.md#public-offline-reader) to list IDs, keep a private note, or export a permitted passage.

### 🚀 Quick Install (Windows)

**One-Click Installer:**
```powershell
# Run in PowerShell as Administrator
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/kaibuzz0/Chain-breaker-public-repo/main/installers/ChainBreaker-Setup.bat" -OutFile "ChainBreaker-Setup.bat"
.\ChainBreaker-Setup.bat
```

**Or manually:**
1. Download `installers/ChainBreaker-Setup.bat`
2. Right-click → "Run as Administrator"
3. Done! ✅

[View all Windows installers →](installers/)

---

## Option 1: Windows (Easiest)

1. Download `install_easy.bat` from this repo
2. **Right-click** → "Run as administrator"
3. Done! 🎉

### Option 2: Linux/Mac

```bash
# Install Python 3.11+ first, then:
git clone https://github.com/kaibuzz0/chain-breaker.git
cd chain-breaker
pip install -r requirements.txt
python vault_cli.py --list
```

### Option 3: Android (Termux)

```bash
pkg update && pkg install python git
git clone https://github.com/kaibuzz0/chain-breaker.git
cd chain-breaker
pip install -r requirements.txt
python vault_cli.py --list
```

---

## 📦 Installation Methods

| Method | Platform | Difficulty |
|--------|----------|------------|
| `install_easy.bat` | Windows | ⭐ Easy |
| `install_unix.sh` | Linux/Mac | ⭐⭐ Medium |
| `install_mobile.sh` | Android | ⭐⭐ Medium |
| Manual | All | ⭐⭐⭐ Hard |

---

## 🔐 Private Repository Access

**The full system with all 73 texts** is in the private repo:

```bash
# Clone private repo (requires access)
git clone https://github.com/kaibuzz0/chain-breaker.git
```

**To request access:** Contact the repository owner

---

## 📚 What's Included

**Public Version:**
- Demo scripts
- Installation tools
- Basic documentation

**Private Version (Full):**
- All 73 sacred texts
- Complete ingestion system
- Multi-node network tools
- Advanced retrieval system

---

## 📖 Documentation

- [INSTALL_GUIDE.md](INSTALL_GUIDE.md) - Installation guide
- [USAGE_GUIDE.md](USAGE_GUIDE.md) - Public reader and full vault commands
- [ARCHITECTURE.md](ARCHITECTURE.md) - Architecture overview

---

## 💬 Support

- 🐛 [Issues](../../issues)
- 📧 Email: [your-email]
- 💬 Discord: [your-discord]

---

**⚡ Preserving Scripture for Eternity ⚡**

## 🎮 Games

Check out our cheesy biblical desktop games!

| Game | Description |
|------|-------------|
| 📜 Scripture Scramble | Unscramble biblical words |
| 🐍 Chain-Breaker Snake | Classic snake with scrolls |
| 📖 Bible Memory Match | Match verse beginnings |

[Play Games →](games/)

---

