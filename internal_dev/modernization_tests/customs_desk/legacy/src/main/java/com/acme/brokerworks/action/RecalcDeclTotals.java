package com.acme.brokerworks.action;

import java.math.BigDecimal;
import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** Line value = quantity x unit value; the header keeps the line total and the line count. */
public class RecalcDeclTotals implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get(ctx.containsKey("clone") ? "clone" : "decl");
        BigDecimal total = BigDecimal.ZERO;
        int cnt = 0;
        for (CustDeclLine l : decl.getLines()) {
            BigDecimal unit = l.getUnitValueAmt() == null ? BigDecimal.ZERO : l.getUnitValueAmt();
            int qty = l.getQty() == null ? 0 : l.getQty();
            l.setLineValueAmt(unit.multiply(BigDecimal.valueOf(qty)));
            total = total.add(l.getLineValueAmt());
            cnt++;
        }
        decl.setLineTotalAmt(total);
        decl.setLineCnt(cnt);
    }
}
