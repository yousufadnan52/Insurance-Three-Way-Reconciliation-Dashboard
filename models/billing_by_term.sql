SELECT insurer_code,policy_number,term_number,currency,
 sum(if(seq=1,written_amount,0)) written,sum(if(seq=1,billed_amount,0)) billed,
 sum(if(seq=1,collected_amount,0)) collected,max(due_date) due,
 bool_or(seq>1) dup,count(distinct (line_of_business,product_code,plan_code))>1 mixed,
 min(line_of_business) lob,min(product_code) product,min(plan_code) plan,
 list([transaction_id,transaction_type,cast(posting_date as varchar),cast(written_amount+collected_amount as varchar),cast(seq as varchar),plan_code,invoice_id,cast(source_row_id as varchar)] order by source_row_id) tx
FROM {{ ref('billing') }} GROUP BY ALL
