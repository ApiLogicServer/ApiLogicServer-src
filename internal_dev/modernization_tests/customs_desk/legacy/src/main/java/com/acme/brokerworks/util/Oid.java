package com.acme.brokerworks.util;

import java.util.UUID;

public final class Oid {
    /** 32 upper-case hex characters, as the database team requires. */
    public static String next() { return UUID.randomUUID().toString().replace("-", "").toUpperCase(); }
    private Oid() {}
}
