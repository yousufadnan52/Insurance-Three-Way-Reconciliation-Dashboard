CREATE VIEW policy AS SELECT * FROM read_csv_auto('policies.csv');
CREATE VIEW billing AS SELECT *,row_number() OVER(PARTITION BY insurer_code,transaction_id ORDER BY source_row_id) seq FROM read_csv_auto('premiums.csv');
CREATE VIEW loss AS SELECT *,row_number() OVER(PARTITION BY insurer_code,claim_id ORDER BY source_row_id) seq FROM read_csv_auto('claims.csv');

-- One invoice per term in this sample. Retain duplicate evidence, count the first posting once.
CREATE VIEW b AS
SELECT insurer_code,policy_number,term_number,currency,
 sum(if(seq=1,written_amount,0)) written,sum(if(seq=1,billed_amount,0)) billed,
 sum(if(seq=1,collected_amount,0)) collected,max(due_date) due,
 bool_or(seq>1) dup,count(distinct (line_of_business,product_code,plan_code))>1 mixed,
 min(line_of_business) lob,min(product_code) product,min(plan_code) plan,
 list([transaction_id,transaction_type,cast(posting_date as varchar),cast(written_amount+collected_amount as varchar),cast(seq as varchar),plan_code,invoice_id,cast(source_row_id as varchar)] order by source_row_id) tx
FROM billing GROUP BY ALL;
CREATE VIEW c AS
SELECT insurer_code,policy_number,term_number,currency,
 min(event_date) first_event,max(event_date) last_event,
 sum(if(seq=1,paid_to_date,0)) paid, bool_or(seq>1) dup,
 count(distinct (line_of_business,product_code,plan_code))>1 mixed,
 min(line_of_business) lob,min(product_code) product,min(plan_code) plan,
 list([claim_id,cast(event_date as varchar),cast(reported_date as varchar),cast(paid_to_date as varchar),cast(outstanding_reserve as varchar),cast(source_row_id as varchar)] order by claim_id) claims
FROM loss GROUP BY ALL;

CREATE VIEW review AS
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
FROM policy LEFT JOIN b USING(insurer_code,policy_number,term_number,currency)
LEFT JOIN c USING(insurer_code,policy_number,term_number,currency);
