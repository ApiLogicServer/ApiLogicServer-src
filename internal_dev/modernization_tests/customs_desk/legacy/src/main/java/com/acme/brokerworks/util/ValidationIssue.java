package com.acme.brokerworks.util;

import java.util.List;

public class ValidationIssue {
    public final String field;
    public final String message;
    public ValidationIssue(String field, String message) { this.field = field; this.message = message; }

    /** Thrown with ALL issues, so the broker sees every problem at once (UAT defect 2211). */
    public static class SubmissionBlockedException extends Exception {
        public final List<ValidationIssue> issues;
        public SubmissionBlockedException(List<ValidationIssue> issues) {
            super(issues.size() + " problem(s) block submission");
            this.issues = issues;
        }
    }
}
