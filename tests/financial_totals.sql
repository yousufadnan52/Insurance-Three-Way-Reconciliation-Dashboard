-- Independently add each linked source amount once, before combining the ledgers.
with premiums as (
    select sum(written_amount) as written, sum(billed_amount) as billed,
           sum(collected_amount) as collected
    from {{ ref('billing') }}
    semi join {{ ref('policy') }} using (insurer_code, policy_number, term_number, currency)
    where seq = 1
), claims as (
    select sum(paid_to_date) as paid
    from {{ ref('loss') }}
    semi join {{ ref('policy') }} using (insurer_code, policy_number, term_number, currency)
    where seq = 1
), dashboard as (
    select sum(written) as written, sum(billed) as billed,
           sum(collected) as collected, sum(paid) as paid
    from {{ ref('review') }}
)
select *
from dashboard d cross join premiums p cross join claims c
where d.written is distinct from p.written
   or d.billed is distinct from p.billed
   or d.collected is distinct from p.collected
   or d.paid is distinct from c.paid
