package com.acme.brokerworks.action;

import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** The screen shows the description, so it is stored with the code (from MASTER_CODE). */
public class SaveStatusDesc implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        MasterCode.Key key = new MasterCode.Key();
        key.listNm = decl.getStatusListNm();
        key.codeVal = decl.getStatusCd();
        MasterCode mc = ctx.em().find(MasterCode.class, key);
        if (mc == null) throw new IllegalStateException("Unknown status code " + decl.getStatusCd());
        decl.setStatusDesc(mc.getCodeDesc());
    }
}
