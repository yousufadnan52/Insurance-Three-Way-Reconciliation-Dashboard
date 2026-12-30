SELECT *,
    row_number() over (partition by insurer_code, transaction_id order by source_row_id) as seq
FROM read_csv_auto('premiums.csv')
