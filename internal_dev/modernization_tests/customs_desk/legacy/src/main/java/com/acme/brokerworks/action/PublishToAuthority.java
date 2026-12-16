package com.acme.brokerworks.action;

import java.util.*;
import javax.jms.*;
import com.acme.brokerworks.entity.*;
import com.acme.brokerworks.util.*;

/** Sends the declaration to the customs authority (queue AUTH.DECL.OUT), after the transaction commits. */
public class PublishToAuthority implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        String only = ctx.param("onlyIfPreviously");
        if (only != null && !Arrays.asList(only.split(",")).contains((String) ctx.get("oldStatusCd"))) return;
        StringBuilder sb = new StringBuilder();
        sb.append("{\"msgType\":\"").append(ctx.param("msgType")).append("\",")
          .append("\"shipment\":\"").append(decl.getShipmentNbr()).append("\",")
          .append("\"port\":\"").append(decl.getEntryPortCd()).append("\",")
          .append("\"value\":").append(decl.getDeclaredValueAmt()).append(",\"lines\":[");
        for (CustDeclLine l : decl.getLines())
            sb.append("{\"hs\":\"").append(l.getHsCd()).append("\",\"qty\":").append(l.getQty())
              .append(",\"value\":").append(l.getLineValueAmt()).append("},");
        if (!decl.getLines().isEmpty()) sb.setLength(sb.length() - 1);
        sb.append("]}");
        JmsSender.afterCommit("AUTH.DECL.OUT", sb.toString());
    }
}
