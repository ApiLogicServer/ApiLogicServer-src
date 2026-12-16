package com.acme.brokerworks.action;

import java.math.BigDecimal;
import java.util.List;
import com.acme.brokerworks.entity.CustDecl;
import com.acme.brokerworks.util.*;
import com.acme.brokerworks.util.ValidationIssue.SubmissionBlockedException;

/** Submit gate: collect every problem (scripts, then the value check), and block with all of them. */
public class ValidateDeclaration implements RuleAction {
    public void execute(RuleContext ctx) throws Exception {
        CustDecl decl = (CustDecl) ctx.get("decl");
        List<ValidationIssue> issues = new DbDeclValidation().check(ctx.em(), decl.getDeclOid(), decl.getAgencyCd());
        BigDecimal declared = decl.getDeclaredValueAmt();
        BigDecimal lines = decl.getLineTotalAmt();
        if (declared != null && lines != null && lines.signum() > 0) {
            // declared value may differ from the lines by at most 10% (freight, rounding)
            BigDecimal diff = declared.subtract(lines).abs();
            if (diff.compareTo(lines.multiply(new BigDecimal("0.10"))) > 0)
                issues.add(new ValidationIssue("DECLARED_VALUE_AMT", "Declared value differs from the line total by more than 10%"));
        }
        if (!issues.isEmpty()) throw new SubmissionBlockedException(issues);
    }
}
