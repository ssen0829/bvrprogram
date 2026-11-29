from .learned import AdaptiveFlight as BaseFlight


class AdaptiveFlight(BaseFlight):
    def update(self,obs,step_index):
        if not isinstance(obs,dict):return
        if self.step_index==step_index and self.time==float(obs.get('time') or 0):return
        super().update(obs,step_index)
        contradicted=self.evasive_targets & self.observed_enemy_shooters
        for target in sorted(contradicted):
            self.evasive_targets.discard(target)
            self.response_evidence.pop(target,None)
            self._event('response_revised',target=target,reason='observed target firing')
        for pid,(target,until) in list(self.tactical_withdrawal.items()):
            if target in contradicted:
                self.tactical_withdrawal.pop(pid,None)
                self._event('adaptive_withdrawal_revised',jet=pid,target=target)
