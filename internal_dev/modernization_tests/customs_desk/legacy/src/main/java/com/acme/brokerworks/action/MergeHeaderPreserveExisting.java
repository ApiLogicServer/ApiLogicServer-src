package com.acme.brokerworks.action;

import java.math.BigDecimal;
import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;

/**
 * The form sends every header field; a field left blank on the screen must not wipe the stored value
 * (brokers save partial forms). Declared value 0 counts as blank (the screen sends 0 for an empty amount).
 */
public class MergeHeaderPreserveExisting implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        CustDecl in = (CustDecl) ctx.get("request");
        if (notBlank(in.getEntryPortCd()))  decl.setEntryPortCd(in.getEntryPortCd());
        if (notBlank(in.getAgencyCd()))     decl.setAgencyCd(in.getAgencyCd());
        if (notBlank(in.getRemarksTxt()))   decl.setRemarksTxt(in.getRemarksTxt());
        BigDecimal v = in.getDeclaredValueAmt();
        if (v != null && v.compareTo(BigDecimal.ZERO) != 0) decl.setDeclaredValueAmt(v);
    }
    private static boolean notBlank(String s) { return s != null && !s.trim().isEmpty(); }
}
