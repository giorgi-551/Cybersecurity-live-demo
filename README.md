# Passkey Live Demo: Website and Supporting Demos

This package contains the local passkey-versus-password website shown in class, the two short Python number demonstrations, the OpenSSL commands for displaying a P-256 public key, and an optional backup slide.

## Contents

- `passkey_web_demo/` — HTML and Python server source for the local sign-in demo. The included `requirements.txt` is used to create a fresh environment; no machine-specific virtual environment is included.
- `part_a_toy_rsa.py` — factors the deliberately tiny RSA modulus n=33, then derives d=7.
- `part_b_openssl_commands.txt` — commands to generate and display a P-256 key pair. The private key is generated locally when the commands are run and is not included here.
- `part_c_search_space.py` — compares toy search, a raw 256-bit key-value sweep, and the classical generic P-256 attack scale.
- `passkey_demo_backup_slide.svg` — optional visual backup for the live number comparison.

## Run the live website (Windows PowerShell)

1. Install Python 3.11 or newer if Python is not already installed. Open PowerShell in this package's `passkey_web_demo` folder.
2. Create an isolated environment and install the single dependency:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   If `py` is not recognized, use the full path to the Python executable, for example:

   ```powershell
   & "$env:LOCALAPPDATA\Python\pythoncore-3.14-64\python.exe" -m venv .venv
   ```

3. Start the server:

   ```powershell
   .\.venv\Scripts\python.exe .\server.py
   ```

4. In the browser, open `http://localhost:8765`.
5. Click **Create a passkey with Windows Hello** and approve with the device PIN. Then click **Sign in with passkey** and approve again. Read the on-page trace: the browser obtains a signed assertion, and the server verifies it using the saved public key.
6. For the comparison, enter the demo password `demo-pass-123` and click **Sign in with password**. The trace describes the local salted PBKDF2 check.
7. Stop the server with Ctrl+C in PowerShell.

The server binds to `127.0.0.1` only. It is a classroom teaching demo, not production authentication software. It stores its registration only in memory; stopping the server clears it. The site does not receive the Windows Hello PIN. A credential created at `localhost` is scoped to that local relying-party ID and is not a credential for a public website.

## Run the number demonstrations

From the package root in PowerShell:

```powershell
py .\part_a_toy_rsa.py
py .\part_c_search_space.py
```

If `py` is unavailable, substitute the full path to `python.exe` (as above).

Part A should report `p=3`, `q=11`, `phi(n)=20`, and `d=7`. This succeeds because n=33 is intentionally tiny; it says nothing about cracking a properly sized RSA key or a passkey.

Part C uses a hypothetical 10 billion guesses or operations per second and 365.25 days per year. Expected values (last digits may vary only in formatting):

- Toy n=33 full candidate-residue sweep: `1.045707E-16 years`.
- Raw 256-bit key-value space: `2^256 = 115,792,089,237,316,195,423,570,985,008,687,907,853,269,984,665,640,564,039,457,584,007,913,129,639,936` candidates.
- Full direct sweep of all 256-bit values: `3.669230E+59 years`.
- P-256 generic classical attack scale: `2^128` group operations, or `1.078290E+21 years` at that same hypothetical rate.
- Compared with the estimated universe age of `1.4E+10 years`, the P-256 scale is about `7.702070E+10` times larger.

Keep the models distinct when presenting: P-256 has about 128-bit classical security, so its generic attack scale is around 2^128 operations. The 2^256 result is a raw sweep of all possible 256-bit strings, not the P-256 attack estimate. These are idealized scale comparisons, not a claim that a specific real attacker can sustain that rate.

## Show a P-256 public key with OpenSSL

See `part_b_openssl_commands.txt`. The private PEM is a demonstration secret generated on the machine and should stay private. The public key is safe to show. This standalone OpenSSL key pair illustrates P-256; it is not the same credential as the WebAuthn passkey created by Windows Hello in the website.

## Classroom safety and scope

The password `demo-pass-123` is intentionally public and only for this local demo. Never reuse or enter a real account password. Do not deploy the server publicly: it is bound to loopback for a controlled classroom demonstration and is not hardened for production use.
