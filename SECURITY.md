# Security Policy

## Supported versions

| Version | Supported | End of security support |
| --- | --- | --- |
| 1.x | Yes | 2031-12-31 |
| < 1.0.0 | No | Not applicable |

The support window for the initial 1.0.0 release assumes publication in December 2026.
Security support includes triage, fixes and release notices for the supported
line. Install the latest 1.x security update. If the release date changes, we
will review and extend the support date as necessary. Reports about older
versions are still welcome.

## Reporting a vulnerability

Please do not open a public issue or attach customer data. Use GitHub’s private
[Report a vulnerability](https://github.com/kneggon/reportaudit-lab/security/advisories/new)
form under Security. Include the affected version, what happened, the smallest
safe reproduction with test data, the impact and any suggested fix.

## What to expect

- We will acknowledge your report within **3 business days**.
- We will send an initial assessment within **10 business days**.
- We aim to provide a fix and coordinate disclosure within **90 days**.
  We will discuss timing and credit with you before publication. Urgent
  notifications to affected users and authorities are handled separately.

## Safe harbour

We will not take legal action for good-faith research that respects privacy,
avoids disruption, uses authorised test data and gives us reasonable time
to fix the problem before disclosure. Please stop and report privately
if you encounter data belonging to someone else.

## Verifying our releases

Download all five release assets into an empty directory. Verify the archive,
the SBOM checksum and the two signed attestations before using the package:

```bash
sha256sum -c SHA256SUMS
gh attestation verify reportaudit-1.0.0.tar.gz --repo kneggon/reportaudit-lab
gh attestation verify reportaudit-1.0.0.tar.gz --repo kneggon/reportaudit-lab --predicate-type https://cyclonedx.org/bom
```

Check the repository, the workflow `.github/workflows/publicar-version.yml`
and the tag `refs/tags/v1.0.0` in the verification result. A valid signature
identifies the build; it does not guarantee that the code is free of defects.
