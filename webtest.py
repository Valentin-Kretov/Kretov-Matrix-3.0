"""Optional browser test with system Chromium and Python Playwright."""
from playwright.sync_api import sync_playwright
import shutil
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"),headless=True,args=['--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1360,'height':940})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8080/')
    for mode,expect in [('analyze','Матрица'),('solve','assert'),('numeric','347'),('python','return')]:
        page.select_option('#mode',mode)
        page.click('#go')
        page.wait_for_function("document.querySelector('#phase').textContent==='Готово'",timeout=10000)
        s=page.inner_text('#out')
        print(mode,s[:85])
        assert expect in s
        if mode=='analyze':page.screenshot(path='results/ui.png')
    assert not errors,errors
    browser.close()
