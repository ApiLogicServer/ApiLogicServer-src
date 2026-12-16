package com.acme.brokerworks.util;

public interface RuleAction {
    void execute(RuleContext ctx) throws Exception;
}
