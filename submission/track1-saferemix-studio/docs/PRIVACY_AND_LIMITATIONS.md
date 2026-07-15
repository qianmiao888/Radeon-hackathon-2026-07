# Privacy and Limitations

## Intended Risk Reduction

SafeRemix Studio aims to reduce the risk of exposing identifiable or sensitive visual information in photographs. It is not a legal, biometric, or anonymity certification system.

## Required Disclosures

- There is no absolute anonymity guarantee.
- Haar Cascade can miss faces and can produce false detections.
- A face not detected after editing may still be recognizable to people or other systems.
- User review of automatic and manual masks is required.
- The CPU placeholder is not the final AI model.
- Local execution reduces source-upload exposure but does not eliminate device, storage, software, or operational privacy risks.
- Natural and artistic edits may contain visible artifacts.
- Users must process only images they are properly authorized to use.

## Data Handling

The default UI decodes the uploaded source for the active request and does not deliberately preserve the original as a permanent project asset. Derived exports are written into a temporary or project runtime directory. Temporary export directories are registered for cleanup when the process exits; users and operators should still review and remove runtime artifacts after a session.

Do not place personal photographs, credentials, tokens, absolute user paths, or unreviewed exports in the repository.

## Quality Report Interpretation

The report checks output dimensions, basic pixel variance, visible changes inside the mask, unexpected changes outside it, and post-edit Haar detections. These signals help identify obvious workflow failures. They do not prove identity removal, consent, privacy compliance, or suitability for publication.
