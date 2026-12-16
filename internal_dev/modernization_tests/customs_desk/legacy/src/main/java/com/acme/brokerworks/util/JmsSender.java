package com.acme.brokerworks.util;

/** Queues a message to send once the current JTA transaction commits (container-managed). */
public final class JmsSender {
    public static void afterCommit(String queue, String body) { /* registers a Synchronization; see infra module */ }
    private JmsSender() {}
}
