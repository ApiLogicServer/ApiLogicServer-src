package com.acme.brokerworks.action;

import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** The screen sends the full grid: replace the lines and parties (orphanRemoval deletes the old rows). */
public class ReplaceLinesAndParties implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        CustDecl in = (CustDecl) ctx.get("request");
        if (in.getLines() != null) {
            decl.getLines().clear();
            int nbr = 1;
            for (CustDeclLine l : in.getLines()) {
                l.setLineOid(Oid.next()); l.setDecl(decl); l.setLineNbr(nbr++);
                decl.getLines().add(l);
            }
        }
        if (in.getParties() != null) {
            decl.getParties().clear();
            for (CustDeclParty p : in.getParties()) {
                p.setPartyOid(Oid.next()); p.setDecl(decl);
                decl.getParties().add(p);
            }
        }
    }
}
