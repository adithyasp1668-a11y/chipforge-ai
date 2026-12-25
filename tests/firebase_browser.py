"""Use ONLY the test server and demo-chipforge emulator. No production credentials."""
from playwright.sync_api import sync_playwright
from uuid import uuid4
import os
from pathlib import Path
folder=Path(os.getenv('TEST_OUTPUT','/tmp'))
root='http://127.0.0.1:8095'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'),args=['--no-sandbox'])
    t=b.new_page(viewport={'width':1400,'height':900})
    t.set_default_timeout(60000)
    errors=[]
    t.on('pageerror',lambda exc:errors.append(str(exc)))
    t.goto(root)
    def button(text):t.get_by_role('button',name=text,exact=True).first.click()
    def wait(text):t.get_by_text(text,exact=True).first.wait_for()
    def fill(email):
        t.locator('#email').fill(email)
        t.locator('#pw').fill('Emulator-Example-45!')
    wait('Sign in to ChipForge')
    t.screenshot(path=str(folder/'Login.png'),full_page=True)
    email=uuid4().hex+'@example.com'
    button('Create an account');fill(email);button('Create account')
    wait('22/22 passed')
    t.screenshot(path=str(folder/'Studio.png'),full_page=True)
    button('Save');button('Save version');wait('Version saved in Projects.')
    button('Sign out');wait('Sign in to ChipForge')
    assert t.request.get(root+'/api/projects').status==401
    button('Create an account');fill(uuid4().hex+'@example.com');button('Create account')
    wait('22/22 passed')
    assert t.request.get(root+'/api/projects').json()==[]
    button("Sign out");button("Forgot password?")
    t.locator('#email').fill(email);button('Send reset link')
    wait('If the email is registered, check your inbox for a password reset link.')
    fill(email);button('Sign in');wait('22/22 passed')
    assert len(t.request.get(root+'/api/projects').json())==1
    button('Sign out')
    t.set_viewport_size({'width':390,'height':844})
    wait('Sign in to ChipForge')
    assert t.evaluate('document.body.scrollWidth')<=390
    assert not errors,errors
    print('PASS: register, session, logout, account isolation, reset request, sign-in, saved data, mobile layout')
    b.close()
