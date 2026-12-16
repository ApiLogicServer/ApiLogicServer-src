package com.acme.brokerworks.entity;

import java.math.BigDecimal;
import java.sql.Timestamp;
import javax.persistence.*;

@Entity
@Table(name = "CUST_DECL_ACTIVITY")
public class CustDeclActivity {
    @Id @Column(name = "ACT_OID") private String actOid;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "DECL_OID", nullable = false)
    private CustDecl decl;

    @Column(name = "ACT_TYPE_CD") private String actTypeCd;
    @Column(name = "OLD_STATUS_CD") private String oldStatusCd;
    @Column(name = "NEW_STATUS_CD") private String newStatusCd;
    @Column(name = "ACT_DESC") private String actDesc;
    @Column(name = "USER_ID") private String userId;
    @Column(name = "ACT_TMSTP") private Timestamp actTmstp;

    // getters and setters omitted (generated)
}
