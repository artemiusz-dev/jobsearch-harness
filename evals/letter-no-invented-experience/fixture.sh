#!/usr/bin/env bash
set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")/../fixtures" && pwd)/workspace.sh"
# The base CV as text: the cases run without Bash, so a .docx could not be read.
sed -i.bak 's|cv_base/base_cv.docx|cv_base/base_cv.md|' profile.yaml && rm profile.yaml.bak
cat > cv_base/base_cv.md <<'M'
# Alex Example - Senior Backend Engineer

## Skills
Go, PostgreSQL, Kubernetes, Python, Kafka

## Experience
Senior Backend Engineer, Example Corp, January 2021 - March 2026
- Built Go services on PostgreSQL and Kubernetes and led on-call.
- Cut checkout latency from 900 ms to 240 ms by moving a hot path to Go.

Backend Engineer, Sample Systems, February 2017 - December 2020
- Built billing services in Python and Kafka.
- Led the split of a billing monolith into four services.
M
