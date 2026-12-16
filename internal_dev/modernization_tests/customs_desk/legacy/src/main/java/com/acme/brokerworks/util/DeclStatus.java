package com.acme.brokerworks.util;

import java.util.*;

/** Status transitions allowed by the business (spec BW-114, rev 3). Anything else is rejected. */
public final class DeclStatus {
    public static final Map<String, Set<String>> ALLOWED = new HashMap<>();
    static {
        ALLOWED.put("DRFT", Set.of("SUBM", "CANC"));
        ALLOWED.put("REJD", Set.of("SUBM", "CANC"));
        ALLOWED.put("TMOT", Set.of("SUBM", "CANC"));
        ALLOWED.put("SUBM", Set.of("ACKD", "REJD", "HELD", "RELS", "TMOT", "CANC"));
        ALLOWED.put("ACKD", Set.of("HELD", "RELS", "REJD", "CANC"));
        ALLOWED.put("HELD", Set.of("RELS", "REJD", "CANC"));
        ALLOWED.put("RELS", Set.of());
        ALLOWED.put("CANC", Set.of());
    }
    /** Authority response code to declaration status. */
    public static final Map<String, String> RESPONSE_STATUS = Map.of(
        "ACK", "ACKD", "REJ", "REJD", "HLD", "HELD", "REL", "RELS");

    public static final Set<String> EDITABLE = Set.of("DRFT", "REJD", "TMOT");

    public static boolean canMove(String from, String to) {
        return ALLOWED.getOrDefault(from, Set.of()).contains(to);
    }
    private DeclStatus() {}
}
