# OPCUA Client AnyLog Certificates Setup

For OPC UA security options, see [OPC-UA Security](../03-%20OPC-UA.md#security).

## Create an OPC UA client certificate

The following AnyLog Enterprise commands create a CA-signed client certificate. Use an existing CA instead of step 1 if appropriate. The `opcua_client` profile adds the AnyLog OPC UA application URI and client authentication extensions to the certificate request.

1. Create a certificate authority:

   ```anylog
   <id generate certificate authority where
       org = OPCUA_CA_NEW and
       hostname = opcua-ca and
       output_name = OPCUA_CA_NEW and
       expiration_days = 3650
   >
   ```

2. Create a client certificate request adding the `opcua_client` profile:

   See [Generating a certificate request](../../../06-%20Networking%20%26%20Security/07-%20Security/01-%20Built-in%20Authentication/01-%20Authentication.md#generating-a-certificate-request) for the available options.

   ```anylog
   <id generate certificate request where
       org = "AnyLog OPC UA Client" and
       output_name = opcua_client_01 and
       profile = opcua_client
   >
   ```

3. Sign the request with the new CA or existing one:

   ```anylog
   <id sign certificate request where
       ca_org = OPCUA_CA_NEW and
       ca_output_name = OPCUA_CA_NEW and
       server_org = "AnyLog OPC UA Client" and
       output_name = opcua_client_01 and
       expiration_days = 730
   >
   ```

The resulting client certificate and key are `!pem_dir/opcua_client_01.crt` and `!pem_dir/opcua_client_01.key`. Configure the server to trust the client certificate or its CA, as required by the server, and protect the private keys.

Use the certificate and key in an OPC UA command:

```anylog
<get opcua struct where
    url = opc.tcp://REMOTE_IP:4840 and
    node = "ns=2;s=MIX-GW01/DMX-002/" and
    user = AAA and
    password = BBB and
    security_policy = Basic256Sha256 and
    security_method = SignAndEncrypt and
    public_cert = !pem_dir/opcua_client_01.crt and
    private_cert = !pem_dir/opcua_client_01.key and
    limit = 10
>
```

Alternatively, this folder contains scripts for creating self-signed PEM client certificates and a [usage guide](./OPCUA%20client%20test%20certificates.md). For example, use existing files created by the scripts:

```anylog
<get opcua struct where
    url = opc.tcp://REMOTE_IP:4840 and
    node = "ns=2;s=MIX-GW01/DMX-002/" and
    user = AAA and
    password = BBB and
    security_policy = Basic256Sha256 and
    security_method = SignAndEncrypt and
    public_cert = !pem_dir/opcua_client_02/client_cert.pem and
    private_cert = !pem_dir/opcua_client_02/client_key.pem and
    limit = 10
>

<get opcua struct where
    url = opc.tcp://REMOTE_IP:4840 and
    node = "ns=2;s=MIX-GW01/DMX-002/" and
    user = AAA and
    password = BBB and
    security_policy = Basic256Sha256 and
    security_method = SignAndEncrypt and
    public_cert = !pem_dir/opcua_client_03/client_cert.pem and
    private_cert = !pem_dir/opcua_client_03/client_key.pem and
    limit = 10
>
```
