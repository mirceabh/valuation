# Prerequisites

## Required tools

| Tool | Minimum version | Usage |
|------|----------------|-------|
| Docker Desktop | Latest | Runs all services (frontend, backend, DB, cache) |
| Node.js | 20.x LTS | Local frontend development only |
| Python | 3.12+ | Local backend development only |

> If you only use Docker to run the application, only Docker Desktop is required.

---

## Installing Docker on Windows 10/11

### Step 1 — Enable WSL2

Open **PowerShell as Administrator** and run:

```powershell
wsl --install
wsl --set-default-version 2
```

Restart your PC when prompted.

### Step 2 — Download Docker Desktop

Go to https://www.docker.com/products/docker-desktop and download the Windows installer.

### Step 3 — Install

Run `Docker Desktop Installer.exe`. Keep the default settings (WSL2 backend is selected by default).
Restart your PC after installation completes.

### Step 4 — Verify

Open PowerShell or Command Prompt:

```powershell
docker --version
docker compose version
```

You should see version numbers for both. If Docker Desktop is not running, start it from the Start Menu first.

---

## Installing Node.js 20 on Windows

Download the **LTS** MSI installer (Windows x64) from https://nodejs.org/en/download and run it.
The installer overwrites any existing Node.js version.

Verify:

```powershell
node --version   # v20.x.x
npm --version    # 10.x.x
```

> Angular 17 requires Node.js >= 18.13. Node 20 LTS is the recommended version.
