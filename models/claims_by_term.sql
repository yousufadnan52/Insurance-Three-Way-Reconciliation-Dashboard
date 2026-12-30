SELECT insurer_code,policy_number,term_number,currency,
 min(event_date) first_event,max(event_date) last_event,
 sum(if(seq=1,paid_to_date,0)) paid, bool_or(seq>1) dup,
 count(distinct (line_of_business,product_code,plan_code))>1 mixed,
 min(line_of_business) lob,min(product_code) product,min(plan_code) plan,
 list([claim_id,cast(event_date as varchar),cast(reported_date as varchar),cast(paid_to_date as varchar),cast(outstanding_reserve as varchar),cast(source_row_id as varchar)] order by claim_id) claims
FROM {{ ref('loss') }} GROUP BY ALL
