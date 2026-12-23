# Fact sheet (excluded from DataHub sync)
Print everything below with one paste, from the dataset folder:

```
python3 - <<'E'
import csv,collections
L=lambda n:list(csv.DictReader(open('data/'+n)))
N={(r['species'],int(r['start_year'])):int(r['animals_shot']) for r in L('national.csv')}; S=lambda s:{y:n for (q,y),n in N.items() if q==s}
M,D,R=S('Moose'),S('Red deer'),S('Wild reindeer'); top=lambda d,k=3,rev=True:sorted(((n,y) for y,n in d.items()),reverse=rev)[:k]
print('seasons by start year; moose',min(M),max(M),'red deer',min(D),max(D),'reindeer',min(R),max(R),'; status of the newest',[(r['species'],r['season'],r['status']) for r in L('national.csv') if int(r['start_year'])>=2025])
print('2025: red deer',D[2025],'moose',M[2025],'ratio',round(D[2025]/M[2025],2),'; 1986: moose per red deer',round(M[1986]/D[1986],2),M[1986],D[1986])
print('moose top',top(M),'2025 against the peak %',round(100*(M[2025]/M[1999]-1)),'; since 1952 the lowest after 1988:',top({y:n for y,n in M.items() if y>1988},2,False),'1988',M[1988]); print('moose 1916-1925',[M[y] for y in range(1916,1926)],'; lowest ever',top(M,3,False),'; 1940',M[1940])
print('red deer top',top(D),'; 1920-1928',[D[y] for y in range(1920,1929)],'; 1952',D[1952],'; 1939-1945',[D[y] for y in range(1939,1946)]); print('red deer above moose in',[y for y in D if D[y]>M[y]])
print('reindeer top',top(R),'lowest',top(R,3,False),'2026',R[2026])
A=collections.Counter()
for r in L('by-age-sex.csv'): n=int(r['animals_shot']); y=int(r['start_year']); A[r['species'],y,r['age']]+=n; A[r['species'],y,r['sex']]+=n; A[r['species'],y]+=n
for s in ('Moose','Red deer'): print(s,'calves %',[(y,round(100*A[s,y,'Calf']/A[s,y],1)) for y in (1986,1999,2025)],'; seasons with more females than males',[y for y in range(1986,2026) if A[s,y,'Female']>A[s,y,'Male']])
print('red deer 2010: county table',D[2010],'age and sex table',A['Red deer',2010])
C=collections.Counter(); K={}
for r in L('by-county.csv'):
    if r['animals_shot']: C[r['species'],r['area'],int(r['start_year'])]+=int(r['animals_shot']); K[r['species'],r['county'],int(r['start_year'])]=int(r['animals_shot'])
P={'South':('Agder','Vestfold og Telemark','Viken','Oslo'),'Innlandet and Trøndelag':('Innlandet','Trøndelag'),'North':('Nordland','Troms og Finnmark'),'West':('Rogaland','Vestland','Møre og Romsdal')}
for p,a in P.items(): t={y:sum(C['Moose',x,y] for x in a) for y in M if y!=1974}; print('moose',p,t[1999],t[2025],'x',round(t[2025]/t[1999],2),'; highest',top(t,1),'; North above South in' if p=='South' else '',[y for y in t if y>=1952 and sum(C['Moose',x,y] for x in P['North'])>t[y]] if p=='South' else '')
print('Agder',C['Moose','Agder',1994],C['Moose','Agder',2025],top({y:C['Moose','Agder',y] for y in M},1),'; Agder red deer 1999, 2025',C['Red deer','Agder',1999],C['Red deer','Agder',2025])
q=sorted(((n,c) for (s,c,y),n in K.items() if s=='Red deer' and y==2025),reverse=True); print('red deer 2025',q); print('Vestland %',round(100*q[0][0]/D[2025],1),'with Møre og Romsdal %',round(100*(q[0][0]+q[1][0])/D[2025],1)); print('moose 2025',sorted(((n,c) for (s,c,y),n in K.items() if s=='Moose' and y==2025),reverse=True)[:4])
print('red deer minus moose',[(y,D[y]-M[y]) for y in range(2006,2012)],'; mid-1980s moose, red deer',[(y,M[y],D[y]) for y in (1984,1985,1986)]); i=lambda y:C['Moose','Innlandet',y]+C['Moose','Trøndelag',y]
print('Innlandet and Trøndelag moose: change since 1999 %',round(100*(i(2025)/i(1999)-1),1),'; share of all moose 2025 %',round(100*i(2025)/M[2025],1))
E
```

Printed on 23 December 2026:

```
seasons by start year; moose 1889 2025 red deer 1892 2025 reindeer 1986 2026 ; status of the newest [('Moose', '2025-2026', 'preliminary'), ('Red deer', '2025-2026', 'preliminary'), ('Wild reindeer', '2025-2026', 'final'), ('Wild reindeer', '2026-2027', 'final')]
2025: red deer 50148 moose 26609 ratio 1.88 ; 1986: moose per red deer 2.62 25511 9732
moose top [(39423, 1999), (38980, 1993), (38564, 2003)] 2025 against the peak % -33 ; since 1952 the lowest after 1988: [(26003, 2023), (26127, 1989)] 1988 24972
moose 1916-1925 [1170, 1246, 1040, 652, 193, 57, 307, 732, 870, 1186] ; lowest ever [(57, 1921), (193, 1920), (210, 1940)] ; 1940 210
red deer top [(54216, 2024), (52840, 2021), (52503, 2023)] ; 1920-1928 [240, 274, 230, 197, 191, 185, 189, 174, 184] ; 1952 562 ; 1939-1945 [531, 60, 74, 85, 71, 54, 545]
red deer above moose in [1920, 1921, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
reindeer top [(9761, 1998), (9686, 1990), (9395, 1996)] lowest [(3269, 2024), (3493, 2023), (3851, 2025)] 2026 4009
Moose calves % [(1986, 30.0), (1999, 32.4), (2025, 39.3)] ; seasons with more females than males []
Red deer calves % [(1986, 18.3), (1999, 22.6), (2025, 32.4)] ; seasons with more females than males [2010, 2019, 2020, 2021, 2022, 2023, 2024, 2025]
red deer 2010: county table 39070 age and sex table 39143
moose South 18017 5921 x 0.33 ; highest [(18017, 1999)] ; North above South in [2022, 2023, 2024, 2025]
moose Innlandet and Trøndelag 17938 13743 x 0.77 ; highest [(18832, 2003)]  
moose North 3016 6731 x 2.23 ; highest [(6804, 2020)]  
moose West 452 214 x 0.47 ; highest [(536, 2011)]  
Agder 6100 1106 [(6100, 1994)] ; Agder red deer 1999, 2025 71 1898
red deer 2025 [(24468, 'Vestland'), (11281, 'Møre og Romsdal'), (4684, 'Trøndelag'), (3827, 'Rogaland'), (1898, 'Agder'), (1875, 'Innlandet'), (1104, 'Telemark'), (594, 'Buskerud'), (221, 'Vestfold'), (88, 'Østfold'), (65, 'Akershus'), (43, 'Nordland'), (0, 'Troms'), (0, 'Oslo'), (0, 'Finnmark')]
Vestland % 48.8 with Møre og Romsdal % 71.3
moose 2025 [(7839, 'Innlandet'), (5904, 'Trøndelag'), (4177, 'Nordland'), (1854, 'Troms')]
red deer minus moose [(2006, -5805), (2007, -3011), (2008, 66), (2009, 1738), (2010, 2661), (2011, 394)] ; mid-1980s moose, red deer [(1984, 24949, 9832), (1985, 25372, 10644), (1986, 25511, 9732)]
Innlandet and Trøndelag moose: change since 1999 % -23.4 ; share of all moose 2025 % 51.6
```

Checked by hand in Statistics Norway's table 06036 (moose by county): the 1974-1975 figure for every county equals its 1975-1976 figure, and they add up to 10,218 (the 1975-1976 total) against 8,581 for the country in 1974-1975. In 1895-1896 the counties add up to 59 more than the country (Oslo's figure is 59); in 1896-1897 to 92 fewer (Østfold and Akershus are zero).

Not from the data: "Preliminary figures", the coverage before 1952, the hunting year and the hunting periods are from Statistics Norway's pages for moose hunting (https://www.ssb.no/en/jord-skog-jakt-og-fiskeri/jakt/statistikk/elgjakt), red deer hunting (.../hjortejakt) and wild reindeer hunting (.../villreinjakt), and the notes to tables 06036 and 06037. The 2025-26 totals and county figures match the tables on those pages. On 23 December 2026 the moose and red deer pages, last updated 20 March 2026, still headed the 2025-26 tables "Preliminary figures". The roe deer note (sample survey to 1992-93) is from table 11183, which ends in 2022-23.
