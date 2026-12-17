# index.html 을 고친 뒤 실행: 1jo/index.html, 2jo/index.html (각각 다른 설치 앱) 을 다시 만듦
s=open('index.html',encoding='utf-8').read()
for n in (1,2):
    head=f'''<link rel="manifest" href="manifest.json?v=3">
<meta name="apple-mobile-web-app-title" content="{n}조 동선">
<link rel="apple-touch-icon" href="../icons/{n}jo-180.png">
<title>{n}조 동선</title>'''
    open(f'{n}jo/index.html','w',encoding='utf-8').write(s.replace('<title>카카오내비 동선</title>',head,1))
