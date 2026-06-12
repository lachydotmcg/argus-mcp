# Security Policy

## Reporting Vulnerabilities

Please do not open public issues for security vulnerabilities.

Report security concerns privately through GitHub's private vulnerability reporting for this repository, or contact the maintainer directly through the GitHub profile linked from the project.

## Scope

This repository is a thin MCP wrapper around Argus. Security-sensitive areas include:

- tool input validation
- authorization prompts and responsible-use safeguards
- report file generation paths
- environment variable handling for API keys
- interactions with MCP clients

## Responsible Use

Argus and `argus-mcp` are defensive privacy tools. They should only be used to investigate your own public footprint or a target you are explicitly authorized to assess.
