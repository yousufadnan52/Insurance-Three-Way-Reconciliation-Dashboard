select policy_number
from {{ ref('policy') }} p
anti join {{ ref('review') }} r on r.id = p.policy_number
