package com.acme.brokerworks.util;

import java.nio.file.*;
import java.util.*;
import javax.persistence.EntityManager;

/** Runs the required-field scripts: the common one, then the agency's own (config/sql/requiredFields). */
public class DbDeclValidation {
    private static final String DIR = "config/sql/requiredFields/";

    public List<ValidationIssue> check(EntityManager em, String declOid, String agencyCd) throws Exception {
        List<ValidationIssue> issues = new ArrayList<>();
        run(em, DIR + "checkCommonRequiredFields.sql", declOid, issues);
        if (agencyCd != null && !"NONE".equals(agencyCd)) {
            Path p = Paths.get(DIR + "checkRequiredFields" + agencyCd + ".sql");
            if (Files.exists(p)) run(em, p.toString(), declOid, issues);
        }
        return issues;
    }

    @SuppressWarnings("unchecked")
    private void run(EntityManager em, String file, String declOid, List<ValidationIssue> issues) throws Exception {
        String sql = new String(Files.readAllBytes(Paths.get(file)));
        List<Object[]> rows = em.createNativeQuery(sql).setParameter("declOid", declOid).getResultList();
        for (Object[] r : rows) issues.add(new ValidationIssue((String) r[0], (String) r[1]));
    }
}
