import gzip,base64
import duckdb,json
from pathlib import Path
db=duckdb.connect()
db.execute(Path('match.sql').read_text())
def read(sql):
    cur=db.execute(sql)
    names=[x[0] for x in cur.description]
    return [dict(zip(names,row)) for row in cur.fetchall()]
rows=read('select * from review order by len(flags) desc,id')
orphans=read("""select policy_number id,line_of_business lob,product_code product,plan_code plan,transaction_id ref,'Premium' kind,posting_date dt,written_amount+collected_amount amount,source_row_id src, invoice_id invoice, NULL event from billing anti join policy using(insurer_code,policy_number,term_number,currency)
union all select policy_number,line_of_business,product_code,plan_code,claim_id,'Claim',reported_date,paid_to_date,source_row_id,NULL,event_date from loss anti join policy using(insurer_code,policy_number,term_number,currency)""")
assert len(rows)==len(set(r['id'] for r in rows))==25000
for table,col,field in [('billing','written_amount','written'),('billing','collected_amount','collected'),('loss','paid_to_date','paid')]:
    total=db.execute(f'select sum({col}) from {table} semi join policy using(insurer_code,policy_number,term_number,currency) where seq=1').fetchone()[0]
    assert total==sum(r[field] for r in rows)
assert all('Past due' not in r['flags'] or str(r['due'])<'2025-12-31' for r in rows)
print(len(rows),sum(bool(r['flags']) for r in rows),len(orphans))
payload=json.dumps([rows,orphans],default=str,separators=(',',':')).replace('<',r'\u003c')
Path('index.html').write_text(Path('template.html').read_text().replace('__DATA__',base64.b64encode(gzip.compress(payload.encode(),mtime=0)).decode()))
