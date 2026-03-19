# Reference: kafka-k8s-setup

## Chart Version Matrix

| Chart Version | Kafka Version | Mode | Notes |
|---|---|---|---|
| 32.4.3 (pinned) | 3.x | KRaft | No ZooKeeper; recommended |

## KRaft Mode (No ZooKeeper)

Chart 32.x uses KRaft mode by default — no ZooKeeper required. This simplifies single-node
Minikube deployments significantly.

## Topic Creation

```bash
# Exec into Kafka pod
kubectl exec -it -n kafka kafka-controller-0 -- /bin/bash

# Create a topic
kafka-topics.sh --bootstrap-server localhost:9092 \
  --create --topic learning.progress-updated \
  --partitions 1 --replication-factor 1

# List topics
kafka-topics.sh --bootstrap-server localhost:9092 --list

# LearnFlow required topics:
# learning.progress-updated
# code.execution-completed
# exercise.assigned
# struggle.detected
```

## Namespace Management

```bash
kubectl get all -n kafka              # see all resources
kubectl delete namespace kafka        # full teardown (use for reset)
```

## Minikube Resource Requirements

Kafka requires at least 2GB RAM. If Minikube has insufficient memory:
```bash
minikube stop
minikube start --cpus=4 --memory=8192 --driver=docker
```

## Configuration Options

To customize resource limits, edit deploy.sh and add Helm `--set` flags:
```bash
--set resources.requests.memory=512Mi
--set resources.limits.memory=2Gi
```

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Pod stuck in Pending | Insufficient memory | Increase Minikube memory to 8GB |
| ImagePullBackOff | Registry unreachable | Check internet, try `helm repo update` |
| CrashLoopBackOff | Config error | `kubectl logs -n kafka <pod>` |
| Timeout in verify.py | Slow start | Set `KAFKA_WAIT_TIMEOUT=600` |

```bash
# View detailed logs
kubectl describe pod -n kafka kafka-controller-0
kubectl logs -n kafka kafka-controller-0
cat /tmp/kafka-deploy.log
```
