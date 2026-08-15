"""Embedded immutable Phase 2A reference parameters."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReferenceParameters:
    """The package-owned, frozen Phase 2A parameter profile.

    There is intentionally no public constructor path from arbitrary user
    parameters into the reference neuron.  This value is an identity-bearing
    implementation detail of version 1.0.0.
    """

    dt_ms: float = 0.025
    celsius_c: float = 37.0
    reference_temperature_c: float = 23.0
    q10: float = 2.3
    capacitance_uF_per_cm2: float = 0.75
    membrane_resistance_ohm_cm2: float = 30000.0
    resting_potential_mV: float = -70.0
    sodium_reversal_mV: float = 60.0
    potassium_reversal_mV: float = -90.0
    calcium_reversal_mV: float = 140.0
    sodium_conductance_pS_per_um2: float = 30000.0
    kv_conductance_pS_per_um2: float = 15000.0
    km_conductance_pS_per_um2: float = 0.0
    ca_conductance_pS_per_um2: float = 0.0
    kca_conductance_pS_per_um2: float = 0.0
    na_vshift_mV: float = -10.0
    na_tha_mV: float = -35.0
    na_qa_mV: float = 9.0
    na_Ra_per_ms: float = 0.182
    na_Rb_per_ms: float = 0.124
    na_thi1_mV: float = -50.0
    na_thi2_mV: float = -75.0
    na_qi_mV: float = 5.0
    na_thinf_mV: float = -65.0
    na_qinf_mV: float = 6.2
    na_Rg_per_ms: float = 0.0091
    na_Rd_per_ms: float = 0.024
    kv_tha_mV: float = 25.0
    kv_qa_mV: float = 9.0
    kv_Ra_per_ms: float = 0.02
    kv_Rb_per_ms: float = 0.002
    km_tha_mV: float = -30.0
    km_qa_mV: float = 9.0
    km_Ra_per_ms: float = 0.001
    km_Rb_per_ms: float = 0.001
    ca_vshift_mV: float = 0.0
    ca_depth_um: float = 0.1
    ca_cainf_mM: float = 100e-6
    ca_taur_ms: float = 200.0
    kca_caix: float = 1.0
    kca_Ra_per_ms: float = 0.01
    kca_Rb_per_ms: float = 0.02
    e_pas_mV: float = -70.0

    @property
    def leak_conductance_S_per_cm2(self) -> float:
        return 1.0 / self.membrane_resistance_ohm_cm2


REFERENCE_PARAMETERS = ReferenceParameters()
