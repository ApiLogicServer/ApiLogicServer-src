package com.acme.brokerworks.action;

import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;

public class LoadDeclaration implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        String oid = (String) ctx.get("declOid");
        CustDecl decl = ctx.em().find(CustDecl.class, oid);
        if (decl == null) throw new IllegalArgumentException("Declaration not found: " + oid);
        ctx.put("decl", decl);
        ctx.put("oldStatusCd", decl.getStatusCd());
    }
}
