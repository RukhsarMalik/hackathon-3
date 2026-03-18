---
name: kafka-k8s-setup
description: >
  Deploy Apache Kafka on Kubernetes using Bitnami Helm chart (chart 32.4.3, Kafka 3.x).
  Creates namespace, installs chart, verifies all pods running. Idempotent.
  Use when: "deploy Kafka", "install Kafka", "set up Kafka on Kubernetes",
  "configure event streaming", "set up message broker", "set up pub/sub infrastructure"
allowed-tools: Bash
---

# Kafka Kubernetes Setup

## When to Use
- Setting up event-driven microservices infrastructure
- User says "deploy Kafka", "install Kafka", "set up Kafka on K8s"

## Instructions
1. Deploy: `bash .claude/skills/kafka-k8s-setup/scripts/deploy.sh`
2. Verify: `python .claude/skills/kafka-k8s-setup/scripts/verify.py`
3. Report output to user

## Validation Checklist
- [ ] All Kafka pods in Running state
- [ ] Namespace `kafka` exists
- [ ] Broker responds to list-topics command

See [REFERENCE.md](./REFERENCE.md) for topic creation and configuration options.
