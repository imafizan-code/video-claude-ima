import json,sys
S,P=sys.argv[1:3]; W=json.load(open(S+'/tx/cut.json'))
# phrase lines; token "text~n" consumes n transcript tokens, "text@a-b" has its own time
L="""Macam mana nak|dapatkan jawapan ni|dengan cepat?|Cikgu, saya tak faham|dengan soalan math ni.|Okey, jangan risau.|Jom cikgu kenalkan|awak satu cara|yang lebih menarik.|Ini Cikgu ILMU,|Malaysia AI Tutor|daripada YTL_AI Labs.|So, murid boleh tanya|apa-apa~2 soalan|menggunakan ayat sendiri|dan dapat penerangan|step by step.|Kan lebih mudah kan?|Betul tak?|Betul!@25.55-25.98|Yang@26.0-26.18 menariknya,|Cikgu ILMU ni|selari dengan silibus|KSSR dan KSSM,|serta menyokong|empat bahasa iaitu|Bahasa Melayu,|Bahasa Inggeris,|Tamil dan Mandarin.|Sebagai seorang guru,|saya lihat Cikgu ILMU ni|sebagai study partner|tambahan untuk membantu|murid lebih memahami|pelajaran dan|ulang_kaji di rumah.|Cuba layari|www.cikguilmu.ai~3|Cikgu ILMU,|jom belajar dengan mudah|bersama Cikgu ILMU."""
i=0; out=[]
for l in L.split('|'):
    ws=[]
    for t in l.split():
        if '@' in t:
            t,r=t.split('@'); a,b=map(float,r.split('-'))
            if t=='Yang': i+=1
        else:
            n=1
            if '~' in t: t,n=t.split('~'); n=int(n)
            a,b=W[i][0],W[i+n-1][1]; src=' '.join(w[2] for w in W[i:i+n]); i+=n
            if src.lower().strip('.,?!')!=t.lower().strip('.,?!'): print('fix',src,'->',t)
        ws.append([t.replace('_',' '),a,b])
    out.append(ws)
assert i==len(W),(i,len(W))
G=[]
for k,ws in enumerate(out):
    a=ws[0][1]; nx=out[k+1][0][1] if k+1<len(out) else 59.0
    G.append(dict(start=round(max(0,a-.03),2),end=round(min(nx-.03,ws[-1][2]+.45),2),words=ws))
json.dump(G,open(P+'/captions.json','w'),ensure_ascii=False,indent=0); print(len(G),'lines, shortest',min(g['end']-g['start'] for g in G))
