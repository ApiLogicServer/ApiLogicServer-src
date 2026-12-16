-- Food inspection agency: every line needs its country of origin; the importer needs an email for notices.
SELECT 'ORIGIN_CTRY_CD', 'Line ' || l.LINE_NBR || ': origin country is required (FOOD)'
  FROM CUST_DECL_LINE l WHERE l.DECL_OID = :declOid AND l.ORIGIN_CTRY_CD IS NULL
UNION ALL
SELECT 'EMAIL_ADDR', 'Importer email is required (FOOD)'
  FROM CUST_DECL_PARTY p WHERE p.DECL_OID = :declOid AND p.PARTY_TYPE_CD = 'IM' AND p.EMAIL_ADDR IS NULL
