-- Steel import monitoring: the HS code is required on every line, and a vendor party.
SELECT 'HS_CD', 'Line ' || l.LINE_NBR || ': HS code is required (STEEL)'
  FROM CUST_DECL_LINE l WHERE l.DECL_OID = :declOid AND l.HS_CD IS NULL
UNION ALL
SELECT 'VENDOR', 'A vendor party is required (STEEL)'
  FROM CUST_DECL d WHERE d.DECL_OID = :declOid
   AND NOT EXISTS (SELECT 1 FROM CUST_DECL_PARTY p WHERE p.DECL_OID = d.DECL_OID AND p.PARTY_TYPE_CD = 'VN')
