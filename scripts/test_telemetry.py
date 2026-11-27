import json
from pathlib import Path
import tempfile
import unittest
from telemetry import analyze


class TelemetryTest(unittest.TestCase):
    def test_terminal_event_and_preserved_positions(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            frames=[{'time':1,'red':{'red_1_fox3_1':{'entity_type':'missile','speed':600,'time_since_creation':2}},'blue':{}},
                    {'time':2,'red':{},'blue':{},'missed':{'red_1_fox3_1':{'time':1.5,'miss_distance':484.9,'target_name':'blue_1'}}}]
            (folder/'frames.jsonl').write_text('\n'.join(json.dumps(f) for f in frames))
            replay=folder/'test.acmi';original='FileType=text/acmi/tacview\nFileVersion=2.2\n#1.0\n1,T=1|2|3\n#2.0\n-1\n'
            replay.write_text(original)
            analyze(folder,str(replay))
            result=json.loads((folder/'missile_outcomes.json').read_text())
            self.assertEqual(result['red_1_fox3_1']['outcome'],'missed')
            self.assertEqual(replay.read_text(),original)
            enriched=(folder/'test_diagnostic.acmi').read_text()
            self.assertIn('Event=Message|missed',enriched)
            self.assertIn('1,T=1|2|3',enriched)
            self.assertIn('-1',enriched)


if __name__=='__main__':unittest.main()
