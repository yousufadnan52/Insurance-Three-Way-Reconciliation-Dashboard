SELECT policy_number id,line_of_business lob,product_code product,plan_code plan,
 effective_date start_date, expiration_date expiry,policy_status status,
 expected_written_amount expected,coalesce(written,0) written,coalesce(billed,0) billed,
 coalesce(collected,0) collected,due,coalesce(paid,0) paid,tx,claims,
 list_filter([
 if(b.dup or c.dup,'Duplicate ID',NULL),
 if(b.mixed or c.mixed or b.lob<>line_of_business or c.lob<>line_of_business or b.product<>product_code or c.product<>product_code or b.plan<>plan_code or c.plan<>plan_code,'Classification',NULL),
 if(first_event<effective_date or last_event>=expiration_date,'Coverage dates',NULL),
 if(abs(expected_written_amount-coalesce(written,0))>0.01,'Written premium',NULL),
 if(billed=0 and collected>0,'Missing invoice',NULL),
 if(billed>0 and collected>billed+0.01,'Excess receipt',NULL),
 if(due<as_of_date and billed-collected>0.01,'Past due',NULL)
 ],lambda x: x is not null) flags
FROM {{ ref('policy') }}
LEFT JOIN {{ ref('billing_by_term') }} b USING(insurer_code,policy_number,term_number,currency)
LEFT JOIN {{ ref('claims_by_term') }} c USING(insurer_code,policy_number,term_number,currency)
