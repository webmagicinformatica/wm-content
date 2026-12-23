# Post-quantum cryptography on AWS: ML-KEM in TLS and ML-DSA keys in AWS KMS

An attacker records your encrypted traffic today. They can't read it, and they don't need to yet. They store it and wait for a quantum computer strong enough to break the key exchange that protected it. This is called **harvest now, decrypt later**, and it is why architects plan for post-quantum cryptography before such a computer exists.

## What a quantum computer would break, and what it wouldn't

- **Public-key cryptography** based on RSA and elliptic curves would be broken by a large enough quantum computer. That covers the **key exchange** in TLS and most **digital signatures** in use today.
- **Symmetric encryption** such as AES-256 stays strong. Data encrypted at rest with AES-256 keys, including AWS KMS symmetric keys, is not the urgent problem.

So the risk is concentrated in two places: key agreement for data in transit, and signatures that must stay trustworthy for many years.

## The new standards

NIST published the first post-quantum standards in 2024:

| Standard | Name | Used for |
|---|---|---|
| FIPS 203 | **ML-KEM** (Module-Lattice-Based Key-Encapsulation Mechanism) | Agreeing a shared secret, for example in TLS |
| FIPS 204 | **ML-DSA** (Module-Lattice-Based Digital Signature Algorithm) | Digital signatures |

## Hybrid post-quantum TLS on AWS

The safe migration step is **hybrid** key agreement: the TLS handshake combines a classical algorithm (X25519) with ML-KEM-768. An attacker would have to break both. AWS KMS, AWS Certificate Manager and AWS Secrets Manager endpoints support hybrid post-quantum TLS and prefer it when the client offers it. On the client side, AWS SDKs can use it through the **AWS Common Runtime (CRT) HTTP client** configured for post-quantum TLS; check the documentation for your SDK.

The cost is small: the handshake carries roughly 1,600 extra bytes and a little extra computation. In AWS's published tests the effect on throughput was negligible.

## ML-DSA signing keys in AWS KMS

AWS KMS supports asymmetric **ML-DSA keys** in three key specs, `ML_DSA_44`, `ML_DSA_65` and `ML_DSA_87`, from lower to higher security levels. You use them with the same `CreateKey`, `Sign` and `Verify` APIs as other asymmetric keys, and the private key never leaves the KMS hardware security modules.

```bash
aws kms create-key --key-spec ML_DSA_65 --key-usage SIGN_VERIFY \
  --description "Firmware signing key"
```

Use them where a signature must survive for a long time: firmware and device updates, software releases, legal documents and long-lived certificates. For messages larger than 4 KB, KMS expects you to compute a short message representative (called mu) yourself and send that instead of the raw message; the documentation explains the steps.

## A worked example

A manufacturer ships firmware to industrial sensors that stay in the field for fifteen years. Its release pipeline calls the AWS KMS `Sign` API with an ML-DSA key, so the private key never sits on a build server. Each sensor stores the matching public key (from `GetPublicKey`) and verifies every update before installing it; a forged or modified update fails verification. Because ML-DSA resists quantum attacks, updates signed today can still be trusted at the end of the sensors' life. Traffic from the pipeline to AWS KMS uses hybrid post-quantum TLS where the SDK supports it.

## A migration plan

1. **Inventory** where public-key cryptography is used: TLS endpoints, VPNs, SSH, code signing, certificates, tokens.
2. **Prioritise by lifetime.** Data that must stay secret for ten years, and signatures that must be trusted for ten years, come first.
3. **Turn on hybrid TLS** where clients and endpoints support it, starting with calls to AWS services that carry secrets.
4. **Keep crypto agility:** algorithms should be configuration, not code, so you can switch again.
5. **Test** handshake size, latency and middleboxes (proxies and firewalls) before production.

## Try it

1. In the AWS KMS console, choose **Create key**, **Asymmetric**, **Sign and verify**, and look for the ML-DSA key specs (availability can vary by Region).
2. Cancel before creating it, or create it and then schedule its deletion with the 7-day minimum waiting period (a KMS key is billed monthly, prorated).

## Exam tips

- "Protect today's traffic from future decryption": **hybrid post-quantum TLS** with ML-KEM.
- "Long-lived signatures that must resist quantum attacks": **ML-DSA keys in AWS KMS**.
- Symmetric AES-256 encryption at rest is not the main quantum risk.
- Crypto agility and an inventory come before any switch.

## Key terms

- **Harvest now, decrypt later:** recording encrypted data today to decrypt it once a quantum computer exists.
- **ML-KEM:** the NIST standard for post-quantum key encapsulation (FIPS 203).
- **ML-DSA:** the NIST standard for post-quantum digital signatures (FIPS 204).
- **Hybrid key agreement:** combining a classical and a post-quantum algorithm in one handshake.
