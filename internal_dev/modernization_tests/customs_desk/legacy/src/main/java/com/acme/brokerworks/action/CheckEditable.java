package com.acme.brokerworks.action;

import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;

/** A declaration can be changed only while it is with the broker (not while the authority has it). */
public class CheckEditable implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        if (!DeclStatus.EDITABLE.contains(decl.getStatusCd()))
            throw new IllegalStateException("Declaration " + decl.getShipmentNbr() + " cannot be changed in status " + decl.getStatusCd());
    }
}
