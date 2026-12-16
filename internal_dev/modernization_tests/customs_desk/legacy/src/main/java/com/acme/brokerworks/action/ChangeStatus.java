package com.acme.brokerworks.action;

import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;

public class ChangeStatus implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        String to = ctx.param("toStatus");
        if (!DeclStatus.canMove(decl.getStatusCd(), to))
            throw new IllegalStateException("Cannot move declaration from " + decl.getStatusCd() + " to " + to);
        decl.setStatusCd(to);
    }
}
