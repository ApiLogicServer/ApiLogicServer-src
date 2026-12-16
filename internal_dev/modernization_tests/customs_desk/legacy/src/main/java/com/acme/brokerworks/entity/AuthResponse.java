package com.acme.brokerworks.entity;

import java.math.BigDecimal;
import java.sql.Timestamp;
import javax.persistence.*;

@Entity
@Table(name = "AUTH_RESPONSE")
public class AuthResponse {
    @Id @Column(name = "RESP_OID") private String respOid;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "DECL_OID", nullable = false)
    private CustDecl decl;

    @Column(name = "RESP_CD") private String respCd;
    @Column(name = "RESP_MSG_TXT") private String respMsgTxt;
    @Column(name = "RESP_TMSTP") private Timestamp respTmstp;

    // getters and setters omitted (generated)
}
