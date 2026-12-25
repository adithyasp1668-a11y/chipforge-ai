"""Test only. Start from the repository root with python -m tests.emulator_server."""
import os,urllib.request,tempfile
from pathlib import Path
import uvicorn
from backend.app.main import app

if __name__=='__main__':
    real=urllib.request.urlopen
    def emulate(request,*args,**kwargs):
        if isinstance(request,urllib.request.Request) and request.full_url.startswith('https://identitytoolkit.googleapis.com/'):
            request=urllib.request.Request(request.full_url.replace('https://identitytoolkit.googleapis.com/','http://127.0.0.1:9099/identitytoolkit.googleapis.com/'),request.data,request.headers)
        return real(request,*args,**kwargs)
    urllib.request.urlopen=emulate
    with tempfile.TemporaryDirectory() as folder:
        os.environ.update(AUTH_MODE='firebase',FIREBASE_PROJECT_ID='demo-chipforge',FIREBASE_WEB_API_KEY='fake-api-key',AGNES_API_KEY='',ALLOWED_UIDS='',SECURE_COOKIE='0',DB=str(Path(folder)/'projects.db'),WORKER='')
        uvicorn.run(app,host='127.0.0.1',port=8095)
