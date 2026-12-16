package com.acme.brokerworks.action;

import java.sql.Timestamp;
import java.util.List;
import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** Batch: a submitted declaration with no response from the authority within N hours times out. */
public class ProcessTimeouts implements RuleAction {
    @SuppressWarnings("unchecked")
    public void execute(RuleContext ctx) throws Exception {
        int hours = Integer.parseInt(ctx.param("timeoutHours"));
        Timestamp cutoff = new Timestamp(System.currentTimeMillis() - hours * 3600_000L);
        List<CustDecl> late = ctx.em().createQuery(
            "select d from CustDecl d where d.statusCd = 'SUBM' and d.submitTmstp < :cutoff " +
            "and not exists (select r from AuthResponse r where r.decl = d)")
            .setParameter("cutoff", cutoff).getResultList();
        for (CustDecl d : late) {
            d.setStatusCd("TMOT");
            d.setStatusDesc("Timed Out");
            LogActivity.write(ctx, d, "TIMEOUT", "SUBM", "TMOT", "No response within " + hours + "h");
        }
    }
}
