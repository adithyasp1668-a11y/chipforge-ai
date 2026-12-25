import io, unittest, json, os
from unittest.mock import patch
from backend.app.schemas.design import Proposal
from backend.app.services.rtl_generator import generate
from backend.app.services.ai_debugger import repair


class AgnesTests(unittest.TestCase):
    @patch.dict(os.environ, AGNES_API_KEY="fixture")
    @patch("urllib.request.urlopen")
    def test_proposal_and_repair(self, request):
        code = "module dut(input a,b,output q); assign q=a^b; endmodule"
        request.side_effect = lambda *args, **kwargs: io.BytesIO(
            json.dumps(dict(choices=[dict(message=dict(content=code))])).encode()
        )
        p = Proposal(name="XOR gate", code="")
        self.assertEqual(generate(p)["code"], code)
        p.code = code
        p.failure = "Mismatch at 6 ns"
        self.assertEqual(repair(p)["code"], code)
        self.assertIn(p.failure, request.call_args.args[0].data.decode())
