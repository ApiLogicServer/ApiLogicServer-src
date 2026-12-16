#!/usr/bin/env bash
# integration/kafka/authority_response_in_reset.sh — reset Kafka topics and log for the authority_response_in pipeline
# (and the outbound declare_out / cancel_out topics).
# Run from project root: bash integration/kafka/authority_response_in_reset.sh
#
# WARNING: deletes and recreates the topics below on the broker, losing their messages. To purge messages WITHOUT deleting
#          the topics, use: curl -X POST http://localhost:5656/consume_debug/authority_response_in/reset
set -e
CONTAINER_CLI=$(command -v docker >/dev/null 2>&1 && echo docker || echo podman)
BROKER_CONTAINER=${BROKER_CONTAINER:-broker1}
BROKER_BOOTSTRAP=${BROKER_BOOTSTRAP:-localhost:9092}
TOPICS="$CONTAINER_CLI exec $BROKER_CONTAINER /opt/kafka/bin/kafka-topics.sh --bootstrap-server $BROKER_BOOTSTRAP"
if [ -f logs/als.log ]; then > logs/als.log && echo "Log cleared."; fi
for t in authority_response_in authority_response_in_processed declare_out cancel_out; do
  $TOPICS --topic $t --delete --if-exists || true
done
sleep 2
for t in authority_response_in authority_response_in_processed declare_out cancel_out; do
  $TOPICS --create --if-not-exists --replication-factor 1 --partitions 1 --topic $t
done
echo "Kafka topics reset."
