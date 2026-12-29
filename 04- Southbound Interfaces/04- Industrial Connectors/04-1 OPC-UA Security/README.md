# OPC UA client certificate scripts

[opcua_cert.sh](./opcua_cert.sh) and [opcua_cert.py](./opcua_cert.py) create a self-signed OPC UA client certificate and matching private key in PEM format. Run either script on the AnyLog node, or copy the generated files to a location accessible to it.

The certificate's application URI defaults to `urn:freeopcua:client`, matching the AnyLog OPC UA client. The OPC UA server may need to trust the client certificate before accepting it.

## Shell script

Requires Bash and OpenSSL. Set the output directory to a directory under the AnyLog node's `!pem_dir`:

```bash
bash opcua_cert.sh --dir /path/to/pem/opcua_client_02
```

Replace `/path/to/pem` with the actual directory; `!pem_dir` is an AnyLog parameter, not a shell variable. Use `bash opcua_cert.sh --help` for the available options. Without `--dir`, the script uses `OPCUA_CERT_DIR`, then `$DATA_DIR/opcua`, or `/app/AnyLog-Network/data/opcua`.

## Python script

Requires Python and the `cryptography` package. The file provides a function rather than a command-line entry point. From this folder, run:

```bash
python3 -c 'from opcua_cert import create_certificate; create_certificate(opcua_dir="/path/to/pem/opcua_client_03")'
```

Replace `/path/to/pem` with the actual directory. Without `opcua_dir`, the function uses `OPCUA_CERT_DIR`, or `/app/AnyLog-Network/anylog/opcua`.

## Use the files

Both scripts produce `client_cert.pem` and `client_key.pem`. Point AnyLog's `public_cert` and `private_cert` options at these files; see the [security examples](../03-%20OPC-UA.md#security).

Keep the private key confidential and store it on persistent storage. The private key is not encrypted. Each client should use its own certificate. Both scripts avoid replacing existing files by default; the shell script supports `--force` and the Python function accepts `force=True` to replace them. Replacing a certificate may require renewed server approval. Verify that both files are present before use.
