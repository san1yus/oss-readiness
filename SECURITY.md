# Security Policy

## Supported Versions

Security fixes target the latest version on the default branch until the project grows enough to maintain release branches.

## Reporting a Vulnerability

Please open a private security advisory on GitHub if available. If not, create an issue with a minimal description and avoid sharing exploit details publicly until there is a fix path.

## Design Notes

`oss-ready` is intended to read only the repository path supplied by the user. It should not inspect unrelated directories, hidden system locations, personal logs, or network resources.
