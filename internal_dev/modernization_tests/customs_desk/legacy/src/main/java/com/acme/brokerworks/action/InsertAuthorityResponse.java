package com.acme.brokerworks.action;

import java.sql.Timestamp;
import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** Inbound message: { "declOid": ..., "respCd": "ACK|REJ|HLD|REL", "msg": ..., "at": ... } */
public class InsertAuthorityResponse implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        AuthResponse r = new AuthResponse();
        r.setRespOid(Oid.next());
        r.setDecl(ctx.em().getReference(CustDecl.class, (String) ctx.get("declOid")));
        r.setRespCd((String) ctx.get("respCd"));
        r.setRespMsgTxt((String) ctx.get("msg"));
        r.setRespTmstp((Timestamp) ctx.get("at"));
        ctx.em().persist(r);
        ctx.put("response", r);
    }
}
