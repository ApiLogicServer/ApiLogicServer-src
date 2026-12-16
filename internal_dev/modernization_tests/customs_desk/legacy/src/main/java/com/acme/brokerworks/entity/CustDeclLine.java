package com.acme.brokerworks.entity;

import java.math.BigDecimal;
import java.sql.Timestamp;
import javax.persistence.*;

@Entity
@Table(name = "CUST_DECL_LINE")
public class CustDeclLine {
    @Id @Column(name = "LINE_OID") private String lineOid;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "DECL_OID", nullable = false)
    private CustDecl decl;

    @Column(name = "LINE_NBR") private Integer lineNbr;
    @Column(name = "HS_CD") private String hsCd;
    @Column(name = "ORIGIN_CTRY_CD") private String originCtryCd;
    @Column(name = "QTY") private Integer qty;
    @Column(name = "UNIT_VALUE_AMT") private BigDecimal unitValueAmt;
    @Column(name = "LINE_VALUE_AMT") private BigDecimal lineValueAmt;

    // getters and setters omitted (generated)
}
