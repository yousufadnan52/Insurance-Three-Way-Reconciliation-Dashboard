-- Keep entries without a matching term out of the linked financial totals.
select policy_number as id, line_of_business as lob, product_code as product,
       plan_code as plan, transaction_id as ref, 'Premium' as kind, posting_date as dt,
       written_amount + collected_amount as amount, source_row_id as src,
       invoice_id as invoice, null as event
from {{ ref('billing') }}
anti join {{ ref('policy') }} using (insurer_code, policy_number, term_number, currency)
union all
select policy_number, line_of_business, product_code, plan_code, claim_id,
       'Claim', reported_date, paid_to_date, source_row_id, null, event_date
from {{ ref('loss') }}
anti join {{ ref('policy') }} using (insurer_code, policy_number, term_number, currency)
