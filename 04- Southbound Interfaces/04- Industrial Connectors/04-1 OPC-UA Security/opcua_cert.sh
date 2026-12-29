#!/bin/bash
# ------------------------------------------------------------------------------
# opcua_cert.sh — Create a self-signed OPC UA client certificate for this node.
#
# The certificate is used by:
#   get opcua struct / get opcua namespace / run opcua client ... and
#     security_policy = Basic256Sha256 and security_method = SignAndEncrypt and
#     public_cert = <dir>/client_cert.pem and private_cert = <dir>/client_key.pem
#
# The application URI in the certificate must match the URI AnyLog presents
# (client.application_uri in anylog_node/api/opcua_client.py), which is
# urn:freeopcua:client. Change it with --uri only if that code changes too.
#
# Each node should have its own certificate. Do not bake one into the image.
# Keep the directory on a volume, or a new certificate (which the OPC UA server
# must approve again) is needed every time the container is recreated.
#
# Usage:
#   bash /app/anylog-init/opcua_cert.sh [--dir DIR] [--uri URI] [--cn NAME]
#                                        [--days N] [--dns NAME] [--force]
#
#   --dir    Output directory (default: $OPCUA_CERT_DIR or $DATA_DIR/opcua
#            or /app/AnyLog-Network/data/opcua)
#   --uri    Application URI (default: urn:freeopcua:client)
#   --cn     Certificate common name (default: anylog-<NODE_NAME or hostname>)
#   --days   Validity in days (default: 730)
#   --dns    DNS name in subjectAltName (default: hostname)
#   --force  Replace an existing certificate and key
#
# Example:
#   docker exec -it anylog-standalone-operator bash /app/anylog-init/opcua_cert.sh
# ------------------------------------------------------------------------------

CERT_DIR="${OPCUA_CERT_DIR:-${DATA_DIR:-/app/AnyLog-Network/data}/opcua}"
APP_URI="urn:freeopcua:client"
HOST_NAME="$(hostname 2>/dev/null || echo localhost)"
CN="anylog-${NODE_NAME:-${HOST_NAME}}"
DAYS=730
DNS_NAME="${HOST_NAME}"
FORCE=false

usage() {
  sed -n '2,34p' "$0" | sed 's/^# \{0,1\}//'
}

while [[ $# -gt 0 ]] ; do
  case $1 in
    --dir)   CERT_DIR=$2;  shift 2 ;;
    --uri)   APP_URI=$2;   shift 2 ;;
    --cn)    CN=$2;        shift 2 ;;
    --days)  DAYS=$2;      shift 2 ;;
    --dns)   DNS_NAME=$2;  shift 2 ;;
    --force) FORCE=true;   shift 1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" ; usage ; exit 1 ;;
  esac
done

if ! command -v openssl >/dev/null 2>&1 ; then
  echo "Error: openssl is not installed in this image."
  echo "       Create the certificate on the host with the same openssl command and copy it in,"
  echo "       or rebuild the image with openssl in runtime-base."
  exit 1
fi

if ! [[ "${DAYS}" =~ ^[0-9]+$ ]] || [[ "${DAYS}" -lt 1 ]] ; then
  echo "Error: --days must be a positive number (got '${DAYS}')"
  exit 1
fi

CERT_FILE="${CERT_DIR}/client_cert.pem"
KEY_FILE="${CERT_DIR}/client_key.pem"

if [[ -f "${CERT_FILE}" || -f "${KEY_FILE}" ]] && [[ "${FORCE}" != "true" ]] ; then
  echo "A certificate already exists in ${CERT_DIR}:"
  openssl x509 -in "${CERT_FILE}" -noout -subject -enddate -fingerprint -sha1 2>/dev/null
  echo "Nothing changed. Use --force to replace it (the OPC UA server must then approve the new one)."
  exit 0
fi

if ! mkdir -p "${CERT_DIR}" ; then
  echo "Error: cannot create ${CERT_DIR}"
  exit 1
fi

# Write to temporary files first, so a failure never leaves a half-written pair.
TMP_CERT="$(mktemp "${CERT_DIR}/.cert.XXXXXX")" || exit 1
TMP_KEY="$(mktemp "${CERT_DIR}/.key.XXXXXX")" || { rm -f "${TMP_CERT}"; exit 1; }
trap 'rm -f "${TMP_CERT}" "${TMP_KEY}"' EXIT

umask 077
if ! OUTPUT=$(openssl req -x509 -newkey rsa:2048 -nodes -sha256 -days "${DAYS}" \
      -keyout "${TMP_KEY}" -out "${TMP_CERT}" \
      -subj "/CN=${CN}" \
      -addext "subjectAltName=URI:${APP_URI},DNS:${DNS_NAME}" \
      -addext "basicConstraints=critical,CA:FALSE" \
      -addext "keyUsage=critical,digitalSignature,nonRepudiation,keyEncipherment,dataEncipherment" \
      -addext "extendedKeyUsage=clientAuth" 2>&1) ; then
  echo "Error: openssl failed to create the certificate:"
  echo "${OUTPUT}"
  exit 1
fi

mv -f "${TMP_KEY}" "${KEY_FILE}" && mv -f "${TMP_CERT}" "${CERT_FILE}" || { echo "Error: cannot write to ${CERT_DIR}"; exit 1; }
chmod 600 "${KEY_FILE}"
chmod 644 "${CERT_FILE}"
trap - EXIT

echo "OPC UA client certificate created"
echo "  Certificate : ${CERT_FILE}"
echo "  Private key : ${KEY_FILE}"
echo "  URI         : ${APP_URI}"
openssl x509 -in "${CERT_FILE}" -noout -subject -enddate -fingerprint -sha1 | sed 's/^/  /'
echo
echo "If the OPC UA server rejects the connection as untrusted, give its administrator"
echo "the certificate file or the SHA1 fingerprint above to approve."
echo
echo "Add these to the opcua command:"
echo "  security_policy = Basic256Sha256 and security_method = SignAndEncrypt and"
echo "  public_cert = ${CERT_FILE} and private_cert = ${KEY_FILE}"