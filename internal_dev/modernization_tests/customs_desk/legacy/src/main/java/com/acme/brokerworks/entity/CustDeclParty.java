package com.acme.brokerworks.entity;

import java.math.BigDecimal;
import java.sql.Timestamp;
import javax.persistence.*;

@Entity
@Table(name = "CUST_DECL_PARTY")
public class CustDeclParty {
    @Id @Column(name = "PARTY_OID") private String partyOid;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "DECL_OID", nullable = false)
    private CustDecl decl;

    @Column(name = "PARTY_TYPE_CD") private String partyTypeCd;
    @Column(name = "PARTY_NM") private String partyNm;
    @Column(name = "ADDR_LINE1_TXT") private String addrLine1Txt;
    @Column(name = "CITY_NM") private String cityNm;
    @Column(name = "CTRY_CD") private String ctryCd;
    @Column(name = "PROV_CD") private String provCd;
    @Column(name = "POSTAL_CD") private String postalCd;
    @Column(name = "EMAIL_ADDR") private String emailAddr;

    // getters and setters omitted (generated)
}
