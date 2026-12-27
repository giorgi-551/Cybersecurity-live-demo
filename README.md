# Passkey vs Password — Live Classroom Demo

A small, self-contained demo built for a cybersecurity class presentation on passkeys: why they resist phishing, and what "cracking" one would actually require. It pairs a real local sign-in website with two short Python scripts that put the math in perspective.

> ⚠️ **Teaching demo only.** The website runs on `localhost`, stores nothing permanently, and is not production authentication software. Never enter a real password into it.

## What's inside

| Item | What it shows |
|---|---|
| `passkey_web_demo/` | A local site with both a passkey and a password login, so you can compare the two side by side |
| `part_a_toy_rsa.py` | Cracks a deliberately tiny RSA key (n = 33) in an instant, to make "what is a successful crack" concrete |
| `part_b_openssl_commands.txt` | Commands to generate and display a real P-256 public key |
| `part_c_search_space.py` | Puts P-256's actual attack cost in context against age-of-the-universe numbers |
| `passkey_demo_backup_slide.svg` | A static backup slide, in case the live demo can't run |

## Quick start

```powershell
cd passkey_web_demo
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\server.py
```

Then open **http://localhost:8765**, create a passkey with Windows Hello, and compare it against the demo password `demo-pass-123`.

If `py` isn't recognized, use the full path to your Python install instead, e.g.:
```powershell
& "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m venv .venv
```

Stop the server any time with `Ctrl+C`. Its passkey registration lives only in memory, so restarting the server clears it.

## The two number demos

```powershell
py .\part_a_toy_rsa.py
py .\part_c_search_space.py
```

**Part A** factors n = 33 into 3 × 11, then derives the private exponent d = 7 — a real, working crack, possible only because the key is tiny on purpose.

**Part C** compares three numbers at a hypothetical 10 billion operations/second:

| Scenario | Result |
|---|---|
| Toy key (33 candidates) | ~1.0 × 10⁻¹⁶ years |
| P-256's real attack cost (2¹²⁸ operations) | ~1.1 × 10²¹ years — about 77 billion times the age of the universe |
| Naive full 256-bit sweep (2²⁵⁶, not a real attack model) | ~3.7 × 10⁵⁹ years |

**The one thing to keep straight:** P-256 is a *256-bit* curve, but its real security level is *128-bit*, because the best generic attack only needs roughly the square root of the full key space. The 2²⁵⁶ row above is shown only for scale — it is not P-256's security level.

## Showing a real P-256 key

See `part_b_openssl_commands.txt`. It generates a fresh key pair and displays only the **public** key — the private key file is a local secret and is never shown or committed.

## Why this exists

The demo is built around one idea: a passkey login sends a *signature over a fresh, one-time challenge*, never a reusable secret. The password login, shown right next to it, sends the actual secret (hashed with salted PBKDF2-SHA256 on the server) — which is what makes phishing and replay possible in the first place. Seeing both flows side by side, with the real numbers behind "how hard would this be to crack," makes that difference concrete instead of abstract.

## Disclaimer

This is coursework material for a single class presentation, not a security product. The website binds to `127.0.0.1` only, keeps no persistent storage, and every number in Part C is an idealized estimate (a hypothetical guess rate, generic classical attacks only) — not a claim about any real attacker's actual speed.
