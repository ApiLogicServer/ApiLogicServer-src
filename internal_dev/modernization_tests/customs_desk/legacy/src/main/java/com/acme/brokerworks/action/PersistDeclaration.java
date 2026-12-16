package com.acme.brokerworks.action;

import java.sql.Timestamp;
import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;

public class PersistDeclaration implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get(ctx.containsKey("clone") ? "clone" : "decl");
        decl.setLastUpdtUserId(ctx.userId());
        decl.setLastUpdtTmstp(new Timestamp(System.currentTimeMillis()));
        ctx.em().merge(decl);
        ctx.em().flush();
    }
}
