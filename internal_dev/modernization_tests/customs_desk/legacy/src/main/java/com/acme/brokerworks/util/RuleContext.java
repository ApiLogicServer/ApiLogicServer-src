package com.acme.brokerworks.util;

import java.util.HashMap;
import javax.persistence.EntityManager;

/** Shared state for one ruleSet run: the request, the loaded declaration, the user, the EntityManager. */
public class RuleContext extends HashMap<String, Object> {
    public EntityManager em() { return (EntityManager) get("em"); }
    public String userId() { return (String) get("userId"); }
    public String param(String name) { return (String) get("param." + name); }
}
