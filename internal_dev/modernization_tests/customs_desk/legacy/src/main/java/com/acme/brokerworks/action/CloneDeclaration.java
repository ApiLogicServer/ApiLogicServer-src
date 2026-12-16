package com.acme.brokerworks.action;

import java.util.ArrayList;
import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** "Copy" button: a new draft for the next shipment, with the same lines and parties. */
public class CloneDeclaration implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl src = (CustDecl) ctx.get("decl");
        CustDecl c = new CustDecl();
        c.setDeclOid(Oid.next());
        c.setShipmentNbr((String) ctx.get("newShipmentNbr"));
        c.setStatusCd("DRFT");
        c.setStatusDesc("Draft");
        c.setAgencyCd(src.getAgencyCd());
        c.setEntryPortCd(src.getEntryPortCd());
        c.setDeclaredValueAmt(src.getDeclaredValueAmt());
        c.setRemarksTxt(src.getRemarksTxt());
        c.setClonedFrom(src);
        // submit time, release date: not copied
        c.setLines(new ArrayList<>());
        for (CustDeclLine l : src.getLines()) {
            CustDeclLine n = new CustDeclLine();
            n.setLineOid(Oid.next()); n.setDecl(c); n.setLineNbr(l.getLineNbr()); n.setHsCd(l.getHsCd());
            n.setOriginCtryCd(l.getOriginCtryCd()); n.setQty(l.getQty()); n.setUnitValueAmt(l.getUnitValueAmt());
            c.getLines().add(n);
        }
        c.setParties(new ArrayList<>());
        for (CustDeclParty p : src.getParties()) {
            CustDeclParty n = new CustDeclParty();
            n.setPartyOid(Oid.next()); n.setDecl(c); n.setPartyTypeCd(p.getPartyTypeCd()); n.setPartyNm(p.getPartyNm());
            n.setAddrLine1Txt(p.getAddrLine1Txt()); n.setCityNm(p.getCityNm()); n.setCtryCd(p.getCtryCd());
            n.setProvCd(p.getProvCd()); n.setPostalCd(p.getPostalCd()); n.setEmailAddr(p.getEmailAddr());
            c.getParties().add(n);
        }
        ctx.em().persist(c);
        ctx.put("clone", c);
    }
}
