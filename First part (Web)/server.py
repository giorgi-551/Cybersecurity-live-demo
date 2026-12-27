"""Local, classroom-only WebAuthn/password comparison demo."""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from webauthn import (
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers.structs import (
    AuthenticatorAttachment,
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

HOST = "127.0.0.1"
PORT = 8765
RP_ID = "localhost"
RP_NAME = "Passkey Class Demo"
ORIGIN = f"http://localhost:{PORT}"
USER_ID = b"passkey-class-demo-user-01"
USER_NAME = "student@example.demo"
DEMO_PASSWORD = "demo-pass-123"
PASSWORD_SALT = secrets.token_bytes(16)
PASSWORD_HASH = hashlib.pbkdf2_hmac("sha256", DEMO_PASSWORD.encode(), PASSWORD_SALT, 310_000)

state: dict[str, object] = {
    "credential_id": None,
    "credential_public_key": None,
    "sign_count": 0,
    "registration_challenge": None,
    "authentication_challenge": None,
    "trace": [],
}
def add_trace(*lines: str) -> None:
    state["trace"] = list(lines)


def json_response(handler: BaseHTTPRequestHandler, status: int, payload: dict) -> None:
    data = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(data)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(data)


class DemoHandler(BaseHTTPRequestHandler):
    server_version = "PasskeyClassDemo/1.0"

    def log_message(self, fmt: str, *args: object) -> None:
        # Keep the terminal calm; the on-page trace is the teaching aid.
        return

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length > 1_000_000:
            raise ValueError("Request is too large")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/status":
            registered = state["credential_id"] is not None
            json_response(self, 200, {"registered": registered, "trace": state["trace"]})
            return
        if path not in ("/", "/index.html"):
            json_response(self, 404, {"error": "Not found"})
            return
        data = Path(__file__).with_name("index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            body = self.read_json()
            if path == "/api/register/options":
                return self.register_options()
            if path == "/api/register/verify":
                return self.register_verify(body)
            if path == "/api/login/options":
                return self.login_options()
            if path == "/api/login/verify":
                return self.login_verify(body)
            if path == "/api/password/login":
                return self.password_login(body)
            json_response(self, 404, {"error": "Not found"})
        except Exception as exc:  # Friendly classroom error; details stay in the server console.
            print(f"Demo endpoint error: {type(exc).__name__}: {exc}")
            json_response(self, 400, {"error": str(exc) or type(exc).__name__})

    def register_options(self) -> None:
        options = generate_registration_options(
            rp_id=RP_ID,
            rp_name=RP_NAME,
            user_id=USER_ID,
            user_name=USER_NAME,
            user_display_name="Class Demo User",
            authenticator_selection=AuthenticatorSelectionCriteria(
                authenticator_attachment=AuthenticatorAttachment.PLATFORM,
                resident_key=ResidentKeyRequirement.PREFERRED,
                user_verification=UserVerificationRequirement.REQUIRED,
            ),
        )
        state["registration_challenge"] = options.challenge
        add_trace(
            "1. Server generated a fresh random challenge.",
            "2. The request is scoped to this site: RP ID localhost.",
            "3. Browser will ask Windows Hello to create a platform credential.",
        )
        json_response(self, 200, {"options": json.loads(options_to_json(options)), "trace": state["trace"]})

    def register_verify(self, body: dict) -> None:
        challenge = state["registration_challenge"]
        if not challenge:
            raise ValueError("Start passkey setup first")
        result = verify_registration_response(
            credential=body.get("credential", {}),
            expected_challenge=challenge,
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
            require_user_verification=True,
        )
        state["credential_id"] = result.credential_id
        state["credential_public_key"] = result.credential_public_key
        state["sign_count"] = result.sign_count
        state["registration_challenge"] = None
        fingerprint = hashlib.sha256(result.credential_public_key).hexdigest()[:20]
        add_trace(
            "4. Browser returned registration data after Windows Hello approval.",
            "5. Server verified the challenge, origin, RP ID, and user verification.",
            "6. Server kept the credential ID and public key in memory.",
            "7. Private key stayed inside the Windows Hello authenticator.",
            f"Public-key fingerprint (SHA-256 prefix): {fingerprint}",
        )
        json_response(self, 200, {"ok": True, "trace": state["trace"]})

    def login_options(self) -> None:
        credential_id = state["credential_id"]
        if not credential_id:
            raise ValueError("Register the demo passkey first")
        options = generate_authentication_options(
            rp_id=RP_ID,
            allow_credentials=[PublicKeyCredentialDescriptor(id=credential_id)],
            user_verification=UserVerificationRequirement.REQUIRED,
        )
        state["authentication_challenge"] = options.challenge
        add_trace(
            "1. Server created a new one-time challenge.",
            "2. Server identified the saved credential by its credential ID.",
            "3. No password or private key was requested from the browser.",
        )
        json_response(self, 200, {"options": json.loads(options_to_json(options)), "trace": state["trace"]})

    def login_verify(self, body: dict) -> None:
        challenge = state["authentication_challenge"]
        if not challenge:
            raise ValueError("Start passkey sign-in first")
        result = verify_authentication_response(
            credential=body.get("credential", {}),
            expected_challenge=challenge,
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
            credential_public_key=state["credential_public_key"],
            credential_current_sign_count=state["sign_count"],
            require_user_verification=True,
        )
        state["sign_count"] = result.new_sign_count
        state["authentication_challenge"] = None
        add_trace(
            "4. Windows Hello approved and the browser returned a signed assertion.",
            "5. Server verified that signature with the saved public key.",
            "6. Challenge and origin checks passed; demo login succeeded.",
            "The private key never left Windows Hello.",
        )
        json_response(self, 200, {"ok": True, "trace": state["trace"]})

    def password_login(self, body: dict) -> None:
        candidate = str(body.get("password", "")).encode("utf-8")
        candidate_hash = hashlib.pbkdf2_hmac("sha256", candidate, PASSWORD_SALT, 310_000)
        ok = hmac.compare_digest(candidate_hash, PASSWORD_HASH)
        if not ok:
            add_trace(
                "1. Browser submitted the demo password to localhost (loopback only).",
                "2. Server derived a PBKDF2-HMAC-SHA-256 hash using a random salt.",
                "3. Constant-time comparison failed; login rejected.",
                "Never type a real password into this classroom demo.",
            )
            json_response(self, 401, {"ok": False, "error": "That demo password did not match.", "trace": state["trace"]})
            return
        add_trace(
            "1. Browser submitted the demo password to localhost (loopback only).",
            "2. Server derived a PBKDF2-HMAC-SHA-256 hash using a random salt.",
            "3. Constant-time comparison succeeded; demo login succeeded.",
            "Never type a real password into this classroom demo.",
        )
        json_response(self, 200, {"ok": True, "trace": state["trace"]})


if __name__ == "__main__":
    with ThreadingHTTPServer((HOST, PORT), DemoHandler) as server:
        print(f"Passkey class demo running at {ORIGIN}")
        print("Local machine only. Demo password: demo-pass-123")
        print("Press Ctrl+C to stop.")
        server.serve_forever()
