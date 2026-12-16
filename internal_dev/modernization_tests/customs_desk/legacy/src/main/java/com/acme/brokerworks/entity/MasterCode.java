package com.acme.brokerworks.entity;

import java.io.Serializable;
import javax.persistence.*;

@Entity
@Table(name = "MASTER_CODE")
@IdClass(MasterCode.Key.class)
public class MasterCode {
    @Id @Column(name = "LIST_NM") private String listNm;
    @Id @Column(name = "CODE_VAL") private String codeVal;
    @Column(name = "CODE_DESC") private String codeDesc;
    @Column(name = "ACTIVE_FLG") private String activeFlg;

    public static class Key implements Serializable {
        String listNm;
        String codeVal;
    }
    // getters and setters omitted (generated)
}
