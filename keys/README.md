# ShieldSafe release verification key · 배포 서명 공개키

For ShieldSafe v1.0.0 release manifests only. This notice does not announce a release. Compare the full fingerprint over a separately trusted channel before trusting the [public key](shieldsafe-v1.pub).

ShieldSafe v1.0.0 배포 명세 검증용 [공개키](shieldsafe-v1.pub)입니다. 이 공지는 정식 출시를 뜻하지 않습니다. 별도로 신뢰하는 경로에서 아래 지문 전체를 대조한 후 사용하세요.

- OpenSSH Ed25519
- `SHA256:sHiJxkpNncbhWUYLwxQKxcrzcn+TJdfRAXoYhOsWLI4`
- Namespace `shieldsafe-release-v1`

```sh
ssh-keygen -lf shieldsafe-v1.pub -E sha256
```
