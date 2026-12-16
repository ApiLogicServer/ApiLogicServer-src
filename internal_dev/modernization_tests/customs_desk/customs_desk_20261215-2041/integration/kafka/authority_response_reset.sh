#!/usr/bin/env bash
# integration/kafka/authority_response_reset.sh — reset Kafka topics and log for the authority_response pipeline.
# Run from project root: bash integration/kafka/authority_response_reset.sh
#
# WARNING: deletes and recreates topics authority_response and authority_response_processed on the broker, losing their
#          messages. To purge messages WITHOUT deleting the topics, use the debug endpoint instead:
#          curl -X POST http://localhost:5656/consume_debug/authority_response/reset
# Broker container: BROKER_CONTAINER (default broker1); bootstrap server inside it: BROKER_BOOTSTRAP (default localhost:9092).

set -e
CONTAINER_CLI=$(command -v docker >/dev/null 2>&1 && echo docker || echo podman)
BROKER_CONTAINER=${BROKER_CONTAINER:-broker1}
BROKER_BOOTSTRAP=${BROKER_BOOTSTRAP:-localhost:9092}
TOPICS="$CONTAINER_CLI exec $BROKER_CONTAINER /opt/kafka/bin/kafka-topics.sh --bootstrap-server $BROKER_BOOTSTRAP"

if [ -f logs/als.log ]; then > logs/als.log && echo "Log cleared."; fi

for topic in authority_response authority_response_processed declaration_declare declaration_cancel; do
  $TOPICS --topic $topic --delete --if-exists || true
done
sleep 2
for topic in authority_response authority_response_processed declaration_declare declaration_cancel; do
  $TOPICS --create --if-not-exists --replication-factor 1 --partitions 1 --topic $topic
done
echo "Kafka topics reset."

# Read a topic from the beginning (increment the group each time):
#   docker exec broker1 /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 \
#     --topic declaration_declare --from-beginning --group fresh-group-1
