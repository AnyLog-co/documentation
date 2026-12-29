import datetime
import os
import socket
import sys
import tempfile

try:
    import cryptography.exceptions
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
except ImportError:
    raise ImportError(f"Failed to import `cryptography` packages(s)")

AUTH_DIR="/app/AnyLog-Network/anylog"
# OPCUA_CERT_DIR = os.getenv("OPCUA_CERT_DIR") or os.path.join(AUTH_DIR, "opcua")
CERT_FILE = None
KEY_FILE = None


def _create_certificate(common_name:str=f"anylog-{os.getenv('NODE_NAME') or socket.gethostname() or 'localhost'}",
                        uri:str="urn:freeopcua:client", days:int=730, dns:str=socket.gethostname() or 'localhost'):

    """
    Create the actual certification
    :args:
        common_name:str -
    """
    ts = datetime.datetime.now(tz=datetime.timezone.utc)
    try:
        pri_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        pub_key = pri_key.public_key()
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, common_name)])
        ski = x509.SubjectKeyIdentifier.from_public_key(pub_key)
    except Exception as error:
        raise Exception(f"Failed to define private / public key for {common_name} (Error: {error})")

    try:
        cert = (
            x509.CertificateBuilder()
            .subject_name(name)
            .issuer_name(name)
            .public_key(pub_key)
            .serial_number(x509.random_serial_number())
            .not_valid_before(ts)
            .not_valid_after(ts + datetime.timedelta(days=days))
            .add_extension(x509.SubjectAlternativeName(
                [x509.UniformResourceIdentifier(uri), x509.DNSName(dns)]), critical=False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.KeyUsage(
                digital_signature=True,
                content_commitment=True,  # also known as nonRepudiation
                key_encipherment=True,
                data_encipherment=True,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False), critical=True)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH]), critical=False)
            .add_extension(ski, critical=False)
            .add_extension(
                x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(ski), critical=False)
            .sign(pri_key, hashes.SHA256())
        )
    except Exception as error:
        raise Exception(f"Failed to define certificate (Error: {error})")

    return cert, pri_key




def _check_cert_details(cert_file):
    """
    Read content in certificate file - if fails raises Error
    """
    raise_error = None
    cert = None
    try:
        with open(cert_file, "rb") as f:
            cert = x509.load_pem_x509_certificate(f.read())
    except (OSError, ValueError) as error:
        raise_error = Exception(f"Failed to read content in {cert_file} (Error: {error})")

    if cert:
        expires = getattr(cert, "not_valid_after_utc", None) or cert.not_valid_after
        try:
            print(f"  Subject     : {cert.subject.rfc4514_string()}")
            print(f"  Expires     : {expires:%Y-%m-%d %H:%M:%S} UTC")
            print(f"  SHA1        : {cert.fingerprint(hashes.SHA1()).hex(':').upper()}")
        except cryptography.exceptions.InvalidKey as error:
            raise_error = cryptography.exceptions.InvalidKey(f"Failed to extract content from {cert_file} (Error: {error})")
    elif not raise_error:
        raise_error = Exception(f"Failed to check certificate details for {cert_file} for unknown reason")

    if raise_error:
       raise raise_error


def _write_cert(cert, key, cert_file, key_file):
    directory = os.path.dirname(cert_file)
    os.makedirs(directory, exist_ok=True) # create directory if DNE

    def _write_temp(data, mode):
        fd, path = tempfile.mkstemp(prefix=".opcua", dir=directory)
        try:
            with open(fd, 'wb') as f:
                f.write(data)
            os.chmod(path, mode)
        except BaseException:
            os.unlink(path)
            raise
        return path

    key_pem =  key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pub_cert = cert.public_bytes(serialization.Encoding.PEM)

    tmps = []
    try:
        tmps.append(_write_temp(data=key_pem, mode=0o600))
        tmps.append(_write_temp(data=pub_cert, mode=0o644))
        # replace only once both files are written, so a failed write leaves the old pair intact
        os.replace(tmps[0], key_file)
        os.replace(tmps[1], cert_file)
    finally:
        for path in tmps:
            if os.path.exists(path):
                os.unlink(path)



def create_certificate(opcua_dir:str=os.getenv("OPCUA_CERT_DIR") or None, force:bool=False):
    """
    Create certificate + key if they do not exist, otherwise print the existing certificate details
    :args:
        force:bool - replace an existing certificate and key (OPC UA server must then approve the new one)
    """
    global CERT_FILE, KEY_FILE
    if not opcua_dir:
        opcua_dir = os.path.join(AUTH_DIR, "opcua")
    os.makedirs(name=opcua_dir, exist_ok=True)
    CERT_FILE = os.path.join(opcua_dir, "client_cert.pem")
    KEY_FILE = os.path.join(opcua_dir, "client_key.pem")

    cert_exists = [path for path in (CERT_FILE, KEY_FILE) if os.path.isfile(path)]
    if len(cert_exists) == 1 and not force:
        raise FileExistsError(f"Error: only {cert_exists[0]} exists; its matching file is missing.\nRestore the missing "
                            +"file, or use force to create a new pair.")
    elif cert_exists and not force:
        # expect read without raised errors
        _check_cert_details(cert_file=CERT_FILE)
    else:
        cert, pri_key = _create_certificate()
        _write_cert(cert=cert, key=pri_key, cert_file=CERT_FILE, key_file=KEY_FILE)
        _check_cert_details(cert_file=CERT_FILE)
