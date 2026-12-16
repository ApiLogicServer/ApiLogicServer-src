-- Returns one row per missing field. :declOid bound by DbDeclValidation.
-- Run for every declaration on Submit.
SELECT 'ENTRY_PORT_CD' AS FIELD_NM, 'Entry port is required' AS MSG_TXT
  FROM CUST_DECL d WHERE d.DECL_OID = :declOid AND d.ENTRY_PORT_CD IS NULL
UNION ALL
SELECT 'DECLARED_VALUE_AMT', 'Declared value is required'
  FROM CUST_DECL d WHERE d.DECL_OID = :declOid AND NVL(d.DECLARED_VALUE_AMT, 0) = 0
UNION ALL
SELECT 'LINE', 'At least one line is required'
  FROM CUST_DECL d WHERE d.DECL_OID = :declOid
   AND NOT EXISTS (SELECT 1 FROM CUST_DECL_LINE l WHERE l.DECL_OID = d.DECL_OID)
UNION ALL
SELECT 'IMPORTER', 'An importer party is required'
  FROM CUST_DECL d WHERE d.DECL_OID = :declOid
   AND NOT EXISTS (SELECT 1 FROM CUST_DECL_PARTY p WHERE p.DECL_OID = d.DECL_OID AND p.PARTY_TYPE_CD = 'IM')
UNION ALL
-- importer address: province and postal code only where the country has them
SELECT 'PROV_CD', 'Importer province is required for CA/US'
  FROM CUST_DECL_PARTY p WHERE p.DECL_OID = :declOid AND p.PARTY_TYPE_CD = 'IM'
   AND p.CTRY_CD IN ('CA', 'US') AND p.PROV_CD IS NULL
UNION ALL
SELECT 'POSTAL_CD', 'Importer postal code is required for CA/US'
  FROM CUST_DECL_PARTY p WHERE p.DECL_OID = :declOid AND p.PARTY_TYPE_CD = 'IM'
   AND p.CTRY_CD IN ('CA', 'US') AND p.POSTAL_CD IS NULL
