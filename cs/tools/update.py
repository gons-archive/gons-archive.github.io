#!/usr/bin/env python3
"""Gon's CS 새 문제 올리기 도구.
  python3 cs/tools/update.py list            장르별 개수
  python3 cs/tools/update.py list sp         그 장르의 모든 문제(번호, 난이도, 문제, 정답)
  python3 cs/tools/update.py find 낱말 ...    문제, 보기, 해설 어디든 그 낱말이 든 문제
  python3 cs/tools/update.py add 새문제.txt   검사한 뒤 cs/pack.json에 추가하고 호수를 1 올림 (문제가 하나라도 걸리면 아무것도 바꾸지 않음)
새문제.txt 형식: '@장르' 줄 아래에 한 줄에 한 문제
  난이도|문제|정답|오답|오답|오답|해설      또는   난이도|문제|O 또는 X|해설
  '=번호 ' 로 시작하면 그 번호의 문제를 고침(예: =1802 2|문제|...)
base.txt는 앱에 들어 있는 문제. 번호 = 장르 안 순서 k가 300 앞이면 장르*300+k, 300부터는 3600+장르*2000+(k-300)이므로 줄을 지우거나 순서를 바꾸지 말 것."""
import json,re,sys,os,difflib
D=os.path.dirname(os.path.abspath(__file__));P=os.path.join(D,'..','pack.json')
G='sp ar en po ec kh wh sc ge ko li it'.split();N='스포츠 예술 대중문화 정치사회 경제 한국사 세계사 과학 지리 우리말 생활음식 기술'.split()
def qid(g,k):return g*300+k if k<300 else 3600+g*2000+k-300
def qg(i):return i//300 if i<3600 else (i-3600)//2000
def qk(i):return i%300 if i<3600 else 300+(i-3600)%2000
def check(l):
    a=l.split('|')
    if a[0] not in('1','2','3'):return '난이도는 1~3'
    if len(a)==4:
        if a[2] not in('O','X'):return 'OX 정답은 O 또는 X'
    elif len(a)==7:
        if len({x.strip() for x in a[2:6]})<4:return '보기가 겹침'
        if max(map(len,a[2:6]))>32:return '보기가 너무 김(32자까지)'
    else:return '칸 수가 맞지 않음'
    if any(not x.strip() for x in a):return '빈칸이 있음'
    if len(a[1])>90:return '문제가 너무 김(90자까지)'
    if not 25<=len(a[-1])<=170:return '해설 길이는 25~170자'
    if re.search(r'[<>\t]|https?:',l):return '쓸 수 없는 글자'
def base():
    q={};g=None;k=0
    for l in open(os.path.join(D,'base.txt'),encoding='utf8').read().splitlines():
        if not l.strip():continue
        if l[0]=='@':g=G.index(l[1:].strip());k=0
        else:q[qid(g,k)]=l;k+=1
    return q
def main():
    pack=json.load(open(P,encoding='utf8'));B=base();cur=dict(B)
    for i,l in pack['add'].items():cur[int(i)]=l
    show=lambda i:(lambda a:print(i,N[qg(i)],a[0],a[1],'=>',a[2]))(cur[i].split('|'))
    if sys.argv[1:2]==['list']:
        for g in sys.argv[2:]:
            for i in sorted(cur):
                if cur[i] and N[qg(i)]==N[G.index(g)]:show(i)
        print('호수',pack['v'],'모두',sum(1 for x in cur.values() if x),{f'{G[k]} {n}':sum(1 for i in cur if qg(i)==k and cur[i]) for k,n in enumerate(N)})
        if len(sys.argv)==2:print('문제가 많아 개수만 보입니다. 새 문제를 낼 장르는 list sp 처럼 장르 기호를 붙여 모두 읽고, 내려는 정답은 find 낱말 로 겹치는지 확인하세요.')
        return
    if sys.argv[1:2]==['find'] and len(sys.argv)>2:
        for w in sys.argv[2:]:
            print('##',w)
            for i in sorted(cur):
                if cur[i] and w in cur[i]:show(i)
        return
    if len(sys.argv)!=3 or sys.argv[1]!='add':print(__doc__);return 2
    err=[];new={};fix={};g=None;norm=lambda s:re.sub(r'[^0-9A-Za-z가-힣]','',s)
    nx={g:max(qk(i) for i in cur if qg(i)==g)+1 for g in range(12)}
    for ln in open(sys.argv[2],encoding='utf8').read().splitlines():
        ln=ln.strip()
        if not ln:continue
        if ln[0]=='@':
            if ln[1:].strip() not in G:err.append('없는 장르 '+ln);g=None
            else:g=G.index(ln[1:].strip())
            continue
        m=re.match(r'=(\d+) (.+)',ln);l=m[2] if m else ln;e=check(l)
        if e:err.append(e+': '+ln);continue
        if m:
            if int(m[1]) not in cur:err.append('없는 번호 '+m[1])
            else:fix[int(m[1])]=l
            continue
        if g is None:err.append('장르가 없음: '+ln);continue
        t=norm(l.split('|')[1]);S=difflib.SequenceMatcher(None,'',t)
        for i,o in {**cur,**new}.items():
            if not o:continue
            p=o.split('|');S.set_seq1(norm(p[1]))
            if S.quick_ratio()<=.45:continue
            r=S.ratio();same=len(p)==7 and norm(p[2])==norm(l.split('|')[2])
            if r>.8 or same and r>.45:err.append(f'비슷한 문제 {i}: {l} <-> {o}')
        if nx[g]>=2300:err.append('장르가 가득 참 '+N[g]);continue
        new[qid(g,nx[g])]=l;nx[g]+=1
    if not new and not fix:err.append('추가할 문제가 없음')
    if err:print('\n'.join(err));print('아무것도 바꾸지 않았습니다.');return 1
    for i,l in {**new,**fix}.items():pack['add'][str(i)]=l
    pack['v']+=1;pack['add']=dict(sorted(pack['add'].items(),key=lambda x:int(x[0])))
    json.dump(pack,open(P,'w',encoding='utf8'),ensure_ascii=False,indent=0);open(P,'a').write('\n')
    print(f"{pack['v']}호: 추가 {len(new)}, 고침 {len(fix)}, 모두 {sum(1 for i,x in {**cur,**new}.items() if x)}문제");print('번호',sorted(new))
if __name__=='__main__':sys.exit(main())
