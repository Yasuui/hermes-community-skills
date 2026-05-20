# ttyd Web Terminal Setup & Troubleshooting

Remote CLI access via [ttyd](https://github.com/tsl0922/ttyd) over Tailscale. Provides browser-based terminal without SSH.

## Architecture

```
Browser → Tailscale (100.x.y.z:7681) → ttyd → /bin/bash -l → user types `hermes`
```

ttyd spawns a PTY, runs bash, and streams via WebSocket to the browser. The hermes CLI runs **inside** that bash shell — it is NOT auto-launched by ttyd.

## Known-Good Launchd Plist

Path: `/Users/agentos/Library/LaunchAgents/ai.hermes.ttyd.plist`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>ai.hermes.ttyd</string>
    <key>ProgramArguments</key>
    <array>
        <string>/opt/homebrew/bin/ttyd</string>
        <string>--port</string>
        <string>7681</string>
        <string>--interface</string>
        <string>TAILSCALE_IP</string>
        <string>--writable</string>
        <string>-t</string>
        <string>fontSize=18</string>
        <string>-t</string>
        <string>cursorBlink=true</string>
        <string>-t</string>
        <string>fontFamily='JetBrains Mono, Menlo, monospace'</string>
        <string>-t</string>
        <string>letterSpacing=0.5</string>
        <string>-t</string>
        <string>lineHeight=1.3</string>
        <string>/bin/bash</string>
        <string>-l</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/agentos/.hermes/logs/ttyd.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/agentos/.hermes/logs/ttyd.error.log</string>
    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>/Users/agentos/.local/bin:/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
        <key>HOME</key>
        <string>/Users/agentos</string>
        <key>USER</key>
        <string>agentos</string>
        <key>TERM</key>
        <string>xterm-256color</string>
        <key>SHELL</key>
        <string>/bin/bash</string>
        <key>TTYD_WEB_TERMINAL</key>
        <string>1</string>
    </dict>
    <key>SessionCreate</key>
    <true/>
</dict>
</plist>
```

## Critical Pitfalls

### 1. DO NOT auto-launch hermes via `exec` in `.bash_profile`

**Symptom:** ttyd shows "execvp error" / "reconnecting" loop. Process exits immediately with code 254.

**Root cause:** Hermes CLI uses `prompt_toolkit` which calls `stdin.raw_mode()` and `loop.add_reader(fd, ...)`. When hermes is launched via `exec` from `.bash_profile` under ttyd, fd 0 is not yet a proper PTY at profile-load time. `prompt_toolkit` crashes with:
```
Warning: Input is not a terminal (fd=0).
OSError: [Errno 22] Invalid argument
```

**Correct approach:** ttyd runs `/bin/bash -l` (just bash). User types `hermes` interactively. At that point stdin IS the ttyd PTY, so prompt_toolkit works.

**Acceptable .bash_profile** (shortcut only, no auto-launch):
```bash
alias h='hermes'
```

### 2. ttyd 1.7.7 does NOT support `--reconnect` flag

**Symptom:** `ttyd: unrecognized option '--reconnect'` in error log. Flag is silently ignored and subsequent arguments may be misinterpreted (the numeric value after `--reconnect` can become part of the command).

**Fix:** Remove `--reconnect` and its value from ProgramArguments entirely.

### 3. Client options for readability (mobile)

ttyd passes `-t key=value` options to xterm.js. Recommended for mobile:

| Option | Value | Purpose |
|--------|-------|---------|
| `fontSize` | `18` | Readable on phone screens |
| `cursorBlink` | `true` | Visible cursor |
| `fontFamily` | `'JetBrains Mono, Menlo, monospace'` | Clean monospace |
| `letterSpacing` | `0.5` | Slight breathing room |
| `lineHeight` | `1.3` | Less cramped lines |

Adjust `fontSize` up to 20-22pt if still too small on mobile.

### 4. Reload pattern (macOS launchd)

```bash
# Correct reload sequence
launchctl bootout gui/$(id -u)/ai.hermes.ttyd
sleep 1
launchctl bootstrap gui/$(id -u) /Users/agentos/Library/LaunchAgents/ai.hermes.ttyd.plist
```

Do NOT use `launchctl unload/load` — it fails on macOS Aqua session agents. Use `bootout/bootstrap`.

### 5. Custom env var for detection

Set `TTYD_WEB_TERMINAL=1` in the plist's EnvironmentVariables. Can be used in `.bash_profile` for conditional behavior — but NOT for auto-launching hermes (see pitfall #1).

## Verification

```bash
# Check ttyd is running and listening
lsof -i :7681

# Check error log for issues
tail -20 /Users/agentos/.hermes/logs/ttyd.error.log

# Verify hermes works from bash
/bin/bash -l -c "hermes --version"
```

## Files

- Plist: `/Users/agentos/Library/LaunchAgents/ai.hermes.ttyd.plist`
- Logs: `/Users/agentos/.hermes/logs/ttyd.{log,error.log}`
- `.bash_profile`: `/Users/agentos/.bash_profile` (aliases only, no exec)
