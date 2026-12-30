import unittest
from streamlit.testing.v1 import AppTest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import engine

class AppTests(unittest.TestCase):
    def test_reports(self):
        original=engine.ROOT
        with TemporaryDirectory() as tmp:
            import shutil
            shutil.copytree(original/'samples',Path(tmp)/'samples')
            engine.model()
            with patch.object(engine,'ROOT',Path(tmp)):
                app=AppTest.from_file(str(original/'app.py'),default_timeout=15).run()
                for n in range(3):
                    app.selectbox[1].select(n).run()
                    app.button[0].click().run()
                    assert not app.exception, app.exception
                    assert app.metric[0].value==str(n+1)
                app.button[0].click().run()
                assert app.metric[0].value=='3' and app.warning
                app.toggle[0].set_value(False).run()
                assert app.metric[0].value=='0'
                app.selectbox[0].select('नेपाली').run()
                app.file_uploader[0].upload('leaf.jpg',(original/'samples/leaf2.jpg').read_bytes(),'image/jpeg').run()
                assert any('अगौटे डढुवा' in x.value for x in app.subheader)
                app.button[0].click().run()
                assert app.metric[0].value=='1' and not app.exception
    def test_expiry(self):
        import sqlite3
        db=sqlite3.connect(':memory:')
        db.execute('create table reports(photo text primary key,place text,label integer,created real)')
        with patch('engine.time.time',return_value=1):
            engine.submit(db,'x','Banepa',6)
        assert not engine.groups(db)
if __name__=='__main__':unittest.main()
