"""Which certificates are trusted."""

import ssl


def context() -> ssl.SSLContext:
    try:
        # certifi's CA bundle: some Python installs ship without root certificates.
        import certifi
    except ImportError:
        # On Android, where Python comes with a bundle of its own.
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())
