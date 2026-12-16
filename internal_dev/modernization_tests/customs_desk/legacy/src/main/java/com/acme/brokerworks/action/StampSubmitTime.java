package com.acme.brokerworks.action;

import java.sql.Timestamp;
import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;

public class StampSubmitTime implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        ((CustDecl) ctx.get("decl")).setSubmitTmstp(new Timestamp(System.currentTimeMillis()));
    }
}
