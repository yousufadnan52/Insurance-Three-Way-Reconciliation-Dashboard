import csv, random
from datetime import date,timedelta
from pathlib import Path

rng=random.Random(45)
cut=date(2025,12,31)
files=[]
def writer(name):
    path=Path(name+'.csv')
    headers=path.read_text().splitlines()[0].split(',')
    f=path.open('w',newline='')
    files.append(f)
    w=csv.writer(f)
    w.writerow(headers)
    def write(row):
        assert len(row)==len(headers)
        w.writerow(row)
    return write
policy,premium,claim=map(writer,['policies','premiums','claims'])
products={'Motor':['Private car','Fleet'],'Health':['Individual','Family'],'Property':['Home','Commercial'],'Life':['Term','Group']}
for i in range(25000):
    lob=rng.choice(list(products))
    product=rng.choice(products[lob])
    plan=rng.choice(['Standard','Plus'])
    start=date(2023,1,1)+timedelta(days=rng.randrange(1096))
    expiry=start.replace(year=start.year+1,day=min(start.day,28) if start.month==2 and start.day==29 else start.day)
    number=f'P{i+1:05}'
    key=[cut,'A01',number,1,lob,product,plan,'USD']
    amt=rng.randint(20,190)*20
    policy(['Admin',i+1]+key+[number+'-1',f'H{i+1}',rng.choice(['Direct','Broker']),rng.choice(['East','West']),start,start,expiry,'','Active' if expiry>cut else 'Expired','Annual',True,amt,product,100000])
    due=start+timedelta(days=30)
    posted=amt+(100 if i%43==0 else -80 if i%71==0 else 0)
    paid=posted-(150 if i%22==0 else -50 if i%91==0 else 0)
    for j in range(3):
        k=key.copy()
        if j==0 and i%307==0:k[2]='X'+number
        if i%151==0 and j==1:k[6]='Other'
        tid=f'T{3*i+j+1}'
        data=k+[tid,'I'+number,'Invoice' if not j else 'Receipt',start,min(cut,start+timedelta(days=j*5)),due,'Premium',0 if j else posted,0 if j else posted,0,0,[0,paid//2,paid-paid//2][j],'']
        premium(['Billing',3*i+j+1]+data)
        if i%229==0 and j==2:premium(['Billing',80000+i]+data)
    for n in range(2 if i%20==0 else int(i%2==1)):
        k=key.copy()
        if i%127==0:k[2]='X'+number
        event=start+timedelta(days=-3 if i%37==0 else rng.randrange(min((expiry-start).days,(cut-start).days+1)))
        reported=min(cut,event+timedelta(days=8))
        amount=rng.randint(1,80)*100
        claim(['Claims',2*i+n+1]+k+[f'C{2*i+n+1}',event,reported,'','Open','Benefit',product,{'Health':'Service','Life':'Benefit event'}.get(lob,'Loss'),amount,amount//2,amount//2,0])
for f in files:f.close()
