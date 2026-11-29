"""A transport failure must never reproduce authenticated request headers."""
import contextlib
import io
from types import SimpleNamespace
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'platform_sync'))
import platform_sync as sync


class RedactionChecks(unittest.TestCase):
    def test_transport_exception_with_sensitive_headers_is_not_printed_or_raised(self):
        sentinel='SECRET_TEST_SESSION_MARKER'
        def failing(*args,**kwargs):
            raise RuntimeError('network failed\nAuthorization: Bearer '+sentinel)
        client=sync.Client.__new__(sync.Client)
        client.cfg={'max_retries':0,'timeout_ms':100}
        client.base='https://invalid.example'
        client.ctx=SimpleNamespace(request=SimpleNamespace(get=failing))
        client._wait_interval=lambda:None
        client._headers=lambda:{'Authorization':'Bearer '+sentinel}
        output=io.StringIO()
        with contextlib.redirect_stdout(output):
            with self.assertRaises(sync.ApiError) as caught:
                client.api('/test')
        self.assertNotIn(sentinel,output.getvalue()+str(caught.exception))
        self.assertNotIn('Authorization',output.getvalue()+str(caught.exception))


if __name__=='__main__':unittest.main()
