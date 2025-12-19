"""
Generate self-signed SSL certificate for HTTPS backend

This creates a self-signed certificate for local network use.
Browsers will show a security warning that you'll need to accept.
"""

import subprocess
import sys
from pathlib import Path


def generate_certificate():
    """Generate self-signed SSL certificate using OpenSSL"""

    # Create certs directory
    cert_dir = Path(__file__).parent / "certs"
    cert_dir.mkdir(exist_ok=True)

    cert_file = cert_dir / "cert.pem"
    key_file = cert_dir / "key.pem"

    # Check if certificates already exist
    if cert_file.exists() and key_file.exists():
        print("✓ SSL certificates already exist:")
        print(f"  Certificate: {cert_file}")
        print(f"  Key: {key_file}")

        response = input("\nOverwrite existing certificates? (y/N): ")
        if response.lower() != 'y':
            print("Keeping existing certificates.")
            return

    print("Generating self-signed SSL certificate...")
    print("(This will be valid for 365 days)")

    # OpenSSL command to generate self-signed certificate
    # -nodes = no DES encryption on private key
    # -x509 = create self-signed certificate instead of certificate request
    # -newkey rsa:2048 = create new 2048-bit RSA key
    # -days 365 = valid for 365 days
    cmd = [
        "openssl", "req", "-x509", "-nodes",
        "-days", "365",
        "-newkey", "rsa:2048",
        "-keyout", str(key_file),
        "-out", str(cert_file),
        "-subj", "/C=US/ST=Local/L=Local/O=ShadowdarkAssistant/CN=shadowdark-backend"
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"\n✓ Certificate generated successfully!")
        print(f"  Certificate: {cert_file}")
        print(f"  Key: {key_file}")
        print("\nNext steps:")
        print("1. Update backend/config.py: Set USE_SSL = True")
        print("2. Restart the backend server")
        print("3. Update Foundry backend URL to: https://YOUR-IP:8000")
        print("4. Accept the browser security warning when Foundry connects")

    except FileNotFoundError:
        print("\n✗ Error: OpenSSL not found!")
        print("\nPlease install OpenSSL:")
        print("  Windows: Download from https://slproweb.com/products/Win32OpenSSL.html")
        print("  Or use: winget install OpenSSL.Light")
        sys.exit(1)

    except subprocess.CalledProcessError as e:
        print(f"\n✗ Error generating certificate: {e}")
        print(f"Output: {e.stderr.decode()}")
        sys.exit(1)


if __name__ == "__main__":
    generate_certificate()
