# Passkey Live Demo: Website and Supporting Demos

This is the local passkey-vs-password website I used in a cybersecurity class presentation, along with two small Python scripts and an OpenSSL walkthrough that put the underlying math in perspective.

## Contents

- `passkey_web_demo/` — HTML and Python server for the local sign-in demo. Includes a `requirements.txt`; no virtual environment is bundled, so create your own (see below).
- `part_a_toy_rsa.py` — factors a deliberately tiny RSA modulus (n=33) and derives the private key, d=7.
- `part_b_openssl_commands.txt` — commands to generate and display a real P-256 public key.
- `part_c_search_space.py` — compares a toy key search, a raw 256-bit key-value sweep, and the real P-256 attack scale.
- `passkey_demo_backup_slide.svg` — a static backup slide for the live comparison, in case something doesn't run.

## Running the website

Needs Python 3.11+. From the `passkey_web_demo` folder:

```bash
python -m venv .venv
```

Activate it:
- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

Then install and run:

```bash
pip install -r requirements.txt
python server.py
```

Open `http://localhost:8765` in your browser.

1. Click **Create a passkey with Windows Hello** (or your OS's equivalent prompt) and approve it with your device PIN or biometric.
2. Click **Sign in with passkey** and approve again. The page traces what happened: the browser gets a signed assertion, and the server verifies it against the saved public key.
3. For comparison, enter the demo password `demo-pass-123` and click **Sign in with password**. The trace shows the salted PBKDF2 check happening server-side.
4. Stop the server with `Ctrl+C` when you're done.

The server only binds to `127.0.0.1` and keeps its registration in memory — restarting it clears everything. It's a teaching demo, not production authentication: don't point it at anything other than localhost, and don't type a real password into it. A credential registered at `localhost` is also scoped to that local address, so it isn't usable as a credential for any real site.

## Running the number demos

From the project root:

```bash
python part_a_toy_rsa.py
python part_c_search_space.py
```

**Part A** should report `p=3`, `q=11`, `phi(n)=20`, `d=7`. It works because n=33 is tiny on purpose — it doesn't say anything about cracking a real RSA key or a passkey.

**Part C** uses a hypothetical 10 billion guesses/operations per second. Expect numbers close to:

- Toy n=33, full sweep: `1.05E-16 years`
- Full sweep of all 256-bit values (2^256): `3.67E+59 years`
- P-256's real generic attack scale (2^128 operations): `1.08E+21 years`
- That's roughly `7.7E+10` times the age of the universe (~1.4E+10 years)

The one distinction worth keeping straight when presenting: P-256 is a 256-bit curve, but its real security level is about 128-bit, since the best generic attack only needs roughly the square root of the full key space. The 2^256 number is there for scale, not as P-256's actual attack cost.

## Showing a real P-256 key

See `part_b_openssl_commands.txt`. It generates a fresh key pair locally and only displays the public half — the private key file is a local secret, never committed or shown on screen.

## A note on the numbers

Everything in Part C is an idealized comparison — a hypothetical guess rate, generic classical attacks only — not a claim about how fast any real attacker could actually go. Treat it as scale, not prediction.
