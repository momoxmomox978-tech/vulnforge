# PORTFORGE 1.0.0 — Intermediate Lab

PORTFORGE is a separate learning track inside the VulnForge repository. It does not replace or modify VulnForge 1.2.1.

## Release profile

- Product: PORTFORGE
- Version: 1.0.0
- Difficulty: Intermediate
- Status: Design baseline
- Runtime: Docker-based, local-only training lab

## Core concept: one exposed port

The learner starts one isolated challenge container. The lab publishes exactly one TCP port on the host, bound to loopback only:

- Host bind: `127.0.0.1:8080`
- Published ports: exactly one
- No public interface binding
- No host networking
- No scanning of public IPs, neighboring devices, or arbitrary network ranges

The learner uses the PORTFORGE interface to inspect that single local lab endpoint, identify the service, review its deliberately imperfect configuration, and complete a guided challenge to retrieve a flag placed inside the challenge container.

## Intermediate challenge flow

1. **Launch** — start one challenge container and verify that only the configured loopback port is published.
2. **Discover** — check the one authorized local endpoint and identify its service and basic metadata.
3. **Analyze** — inspect the challenge's provided hints, HTTP responses, and configuration clues.
4. **Validate** — demonstrate the specific weakness using the challenge's bounded, documented exercise path.
5. **Capture** — retrieve the challenge flag from the lab and submit it to the local validator.
6. **Review** — show why the weakness exists and the defensive remediation.

## Safety and isolation requirements

- All targets must be intentionally vulnerable containers owned by this project.
- The tool must accept only the active lab target identifier, not arbitrary hostnames or IP ranges.
- Bind the published service to `127.0.0.1`; reject wildcard/public binds.
- Do not add reverse shells, persistence, credential theft, stealth, evasion, or actions against third-party systems.
- Stop and remove the challenge container cleanly when the learner exits.
- Validate that the port mapping count is exactly one before reporting the lab as ready.
- If Docker is unavailable or the port is already occupied, fail clearly without silently choosing or opening another port.

## Suggested project layout

```text
PORTFORGE/
  README.md
  config/
    lab.json
  challenges/
    intermediate-01/
      README.md
      Dockerfile
      app/
      tests/
  portforge/
    __init__.py
    cli.py
    lab.py
    discovery.py
    validator.py
  tests/
    test_single_port_policy.py
    test_lab_lifecycle.py
```

## Acceptance checks for 1.0.0

- [ ] Starting the lab publishes exactly one TCP port.
- [ ] The host binding is exactly `127.0.0.1`, never `0.0.0.0` or a public interface.
- [ ] Discovery is restricted to the active lab endpoint and configured port.
- [ ] A learner can identify the service and complete the intermediate challenge.
- [ ] The validator accepts the correct flag and rejects incorrect submissions.
- [ ] Stop removes the lab container and releases the port.
- [ ] Automated tests cover port count, loopback binding, target restrictions, flag validation, and cleanup.
- [ ] Documentation explains the vulnerability and its defensive fix.

This file records the initial design. It does not claim that the executable implementation or tests are complete yet.
