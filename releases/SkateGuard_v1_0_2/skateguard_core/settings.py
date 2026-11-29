"""Frozen release parameters; ordinary Python data, no deserialization."""
SETTINGS = {'agent': {'defense': True,
           'defense_hold_s': 20,
           'dynamic_launch': False,
           'threat_range_m': 45000,
           'threat_ttc_s': 45,
           'urgent_range_m': 45000},
 'wall': {'dor_m': 45000,
          'mrr_m': 60000,
          'out_policy': 'skate',
          'skate_shot_range_m': 60000}}
