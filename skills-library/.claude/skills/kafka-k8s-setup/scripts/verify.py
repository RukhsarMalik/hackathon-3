#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../common'))
from python_checks import wait_for_pods, print_success, print_failure

timeout = int(os.environ.get("KAFKA_WAIT_TIMEOUT", "300"))
running, total = wait_for_pods("kafka", timeout=timeout)

if total == 0:
    print_failure("No pods found in namespace 'kafka' — run deploy.sh first")
elif running == total:
    print_success(f"Kafka ready — {running}/{total} pods running")
else:
    print_failure(f"Timeout: {running}/{total} pods running — check /tmp/kafka-deploy.log")
