# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - 2026-04-01

### Added
- Integrated **SMART on FHIR (EHR Launch)** flow based on the "Bone Osteoporosis" app architecture. - Young
- Added **Dynamic Discovery**: Automatically detects `authorize` and `token` endpoints via `.well-known/smart-configuration` or FHIR `metadata`. - Young
- Added **Launch Endpoint**: New `/launch` GET route to initiate EHR launch with state-encoded `iss`. - Young
- Added **SmartState Handling**: Use Cases now handle base64url encoded state payloads for multi-server support. - Young
- Added `SmartAuthClient` in infrastructure for OIDC-compliant discovery and token exchange. - Young
- Added `SmartAuthAdapter` to bridge infrastructure with domain auth interface. - Young

### Changed
- Updated `IAuthInterface` to support dynamic endpoints and SMART-specific fields (e.g., `patient` ID). - Young
- Updated `AuthUseCases` to orchestrate the full SMART flow (Discovery -> Launch -> Callback). - Young
- Updated `TokenEntity` to include the `patient` ID returned during SMART token exchange. - Young
- Updated `routes.py` and `schemas.py` to support the new authentication flow. - Young
