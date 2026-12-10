#!/usr/bin/env python3
"""Create the fixed signing key for this custom (Korean) Round Sync build.

A PKCS#12 keystore is used because it can be produced without a JDK; Android
Gradle Plugin signs with it when storeType 'PKCS12' is set (see app/build.gradle).

Run only once. Regenerating the keystore changes the signing identity, and an
already installed build can then no longer be updated in place (it has to be
uninstalled first). The output files are committed on purpose so that every
future build of this fork uses the same key:
  ci/roundsync-ko.keystore   PKCS#12 keystore (alias: roundsync-ko)
  ci/signing.properties      passwords + alias read by app/build.gradle
"""
import json
import secrets
import string
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID

ROOT = Path(__file__).resolve().parent.parent
CI = ROOT / "ci"
ALIAS = "roundsync-ko"
STOREFILE = "ci/roundsync-ko.keystore"


def main():
    CI.mkdir(exist_ok=True)
    alphabet = string.ascii_letters + string.digits
    password = "".join(secrets.choice(alphabet) for _ in range(28))

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name(
        [
            x509.NameAttribute(NameOID.COMMON_NAME, "Round Sync KO custom build (kksshh231-debug)"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Round Sync KO"),
            x509.NameAttribute(NameOID.COUNTRY_NAME, "KR"),
        ]
    )
    now = datetime.now(timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=365 * 30))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )

    blob = pkcs12.serialize_key_and_certificates(
        name=ALIAS.encode(),
        key=key,
        cert=cert,
        cas=None,
        encryption_algorithm=serialization.BestAvailableEncryption(password.encode()),
    )
    (ROOT / STOREFILE).write_bytes(blob)
    (CI / "signing.properties").write_text(
        "# Signing identity of this fork's custom builds. Committed on purpose so that\n"
        "# every later build keeps the same update signature. Do not regenerate.\n"
        f"storeFile={STOREFILE}\n"
        f"storeType=PKCS12\n"
        f"keyAlias={ALIAS}\n"
        f"storePassword={password}\n"
        f"keyPassword={password}\n",
        encoding="utf-8",
    )

    # read it back to prove the keystore opens with the written password
    loaded_key, loaded_cert, _ = pkcs12.load_key_and_certificates(blob, password.encode())
    print(
        json.dumps(
            {
                "keystore": STOREFILE,
                "bytes": len(blob),
                "alias": ALIAS,
                "cert_subject": loaded_cert.subject.rfc4514_string(),
                "cert_not_after": loaded_cert.not_valid_after_utc.isoformat(),
                "key_size": loaded_key.key_size,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
