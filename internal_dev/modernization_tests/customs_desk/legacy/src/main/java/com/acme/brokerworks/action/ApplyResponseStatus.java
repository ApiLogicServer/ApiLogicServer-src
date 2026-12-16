package com.acme.brokerworks.action;

import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** The authority's response moves the declaration; a release also sets the release date. */
public class ApplyResponseStatus implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        AuthResponse r = (AuthResponse) ctx.get("response");
        String to = DeclStatus.RESPONSE_STATUS.get(r.getRespCd());
        if (to == null) throw new IllegalArgumentException("Unknown response code " + r.getRespCd());
        if (!DeclStatus.canMove(decl.getStatusCd(), to)) {
            ctx.put("ignored", "response " + r.getRespCd() + " in status " + decl.getStatusCd());
            return;   // late or duplicate response: keep it on file, do not move the declaration
        }
        decl.setStatusCd(to);
        if ("RELS".equals(to)) decl.setReleaseDt(new java.util.Date(r.getRespTmstp().getTime()));
    }
}
