package com.acme.brokerworks.entity;

import java.math.BigDecimal;
import java.sql.Timestamp;
import java.util.Date;
import java.util.List;
import javax.persistence.*;

@Entity
@Table(name = "CUST_DECL")
public class CustDecl {
    @Id @Column(name = "DECL_OID") private String declOid;
    @Column(name = "SHIPMENT_NBR") private String shipmentNbr;
    @Column(name = "STATUS_LIST_NM") private String statusListNm = "DECL_STATUS";
    @Column(name = "STATUS_CD") private String statusCd;
    @Column(name = "STATUS_DESC") private String statusDesc;
    @Column(name = "AGENCY_CD") private String agencyCd;
    @Column(name = "ENTRY_PORT_CD") private String entryPortCd;
    @Column(name = "DECLARED_VALUE_AMT") private BigDecimal declaredValueAmt;
    @Column(name = "LINE_TOTAL_AMT") private BigDecimal lineTotalAmt;
    @Column(name = "LINE_CNT") private Integer lineCnt;
    @Column(name = "REMARKS_TXT") private String remarksTxt;
    @Column(name = "SUBMIT_TMSTP") private Timestamp submitTmstp;
    @Column(name = "RELEASE_DT") private Date releaseDt;
    @Column(name = "LAST_UPDT_USER_ID") private String lastUpdtUserId;
    @Column(name = "LAST_UPDT_TMSTP") private Timestamp lastUpdtTmstp;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "CLONED_FROM_OID")
    private CustDecl clonedFrom;

    @OneToMany(mappedBy = "decl", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<CustDeclLine> lines;

    @OneToMany(mappedBy = "decl", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<CustDeclParty> parties;

    // getters and setters omitted (generated)
}
