package com.acme.brokerworks.action;

import java.sql.Timestamp;
import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** Every button leaves an activity row: what was done, by whom, and the status before and after. */
public class LogActivity implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get(ctx.containsKey("clone") ? "clone" : "decl");
        String desc = ctx.containsKey("ignored") ? "Ignored " + ctx.get("ignored") : null;
        write(ctx, decl, ctx.param("actType"), (String) ctx.get("oldStatusCd"), decl.getStatusCd(), desc);
    }
    static void write(RuleContext ctx, CustDecl decl, String type, String oldSt, String newSt, String desc) {
        CustDeclActivity a = new CustDeclActivity();
        a.setActOid(Oid.next()); a.setDecl(decl); a.setActTypeCd(type);
        a.setOldStatusCd(oldSt); a.setNewStatusCd(newSt); a.setActDesc(desc);
        a.setUserId(ctx.userId()); a.setActTmstp(new Timestamp(System.currentTimeMillis()));
        ctx.em().persist(a);
    }
}
