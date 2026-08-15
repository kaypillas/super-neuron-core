"""Frozen Phase 2A channel dynamics and RK4 derivative support."""

from __future__ import annotations

from dataclasses import dataclass
from math import exp

from .parameters import REFERENCE_PARAMETERS, ReferenceParameters
from .state import NeuronState

FARADAY_C_PER_MOL = 96485.33212
MILLI_TO_BASE = 1e-4


@dataclass(frozen=True)
class Derivatives:
    dv_mV_per_ms: float
    dm_na_per_ms: float
    dh_na_per_ms: float
    dn_kv_per_ms: float
    dn_km_per_ms: float
    dm_ca_per_ms: float
    dh_ca_per_ms: float
    dn_kca_per_ms: float
    dcai_mM_per_ms: float


def _efun(z: float) -> float:
    if abs(z) < 1e-6:
        return 1.0 - z / 2.0
    return z / (exp(z) - 1.0)


def clamp_state(state: NeuronState) -> NeuronState:
    return NeuronState(
        v_mV=state.v_mV,
        m_na=_clamp01(state.m_na),
        h_na=_clamp01(state.h_na),
        n_kv=_clamp01(state.n_kv),
        n_km=_clamp01(state.n_km),
        m_ca=_clamp01(state.m_ca),
        h_ca=_clamp01(state.h_ca),
        n_kca=_clamp01(state.n_kca),
        cai_mM=max(state.cai_mM, 0.0),
    )


def initial_state(
    parameters: ReferenceParameters = REFERENCE_PARAMETERS,
) -> NeuronState:
    resting_v = parameters.resting_potential_mV
    na_minf, _, na_hinf, _ = na_rates(resting_v, parameters)
    kv_ninf, _ = kv_rates(resting_v, parameters)
    km_ninf, _ = km_rates(resting_v, parameters)
    ca_minf, _, ca_hinf, _ = ca_rates(resting_v, parameters)
    return NeuronState(
        v_mV=resting_v,
        m_na=na_minf,
        h_na=na_hinf,
        n_kv=kv_ninf,
        n_km=km_ninf,
        m_ca=ca_minf,
        h_ca=ca_hinf,
        n_kca=kca_rates(parameters.ca_cainf_mM, parameters)[0],
        cai_mM=parameters.ca_cainf_mM,
    )


def currents(
    state: NeuronState, p: ReferenceParameters = REFERENCE_PARAMETERS
) -> dict[str, float]:
    s = clamp_state(state)
    return {
        "i_leak": p.leak_conductance_S_per_cm2 * (s.v_mV - p.e_pas_mV),
        "i_na": MILLI_TO_BASE
        * p.sodium_conductance_pS_per_um2
        * s.m_na**3
        * s.h_na
        * (s.v_mV - p.sodium_reversal_mV),
        "i_kv": MILLI_TO_BASE
        * p.kv_conductance_pS_per_um2
        * s.n_kv
        * (s.v_mV - p.potassium_reversal_mV),
        "i_km": MILLI_TO_BASE
        * p.km_conductance_pS_per_um2
        * s.n_km
        * (s.v_mV - p.potassium_reversal_mV),
        "i_ca": MILLI_TO_BASE
        * p.ca_conductance_pS_per_um2
        * s.m_ca**2
        * s.h_ca
        * (s.v_mV - p.calcium_reversal_mV),
        "i_kca": MILLI_TO_BASE
        * p.kca_conductance_pS_per_um2
        * s.n_kca
        * (s.v_mV - p.potassium_reversal_mV),
    }


def derivatives(
    state: NeuronState,
    injected_current_mA_per_cm2: float,
    p: ReferenceParameters = REFERENCE_PARAMETERS,
) -> Derivatives:
    s = clamp_state(state)
    i = currents(s, p)
    membrane_current = injected_current_mA_per_cm2 - sum(i.values())
    dv = membrane_current / p.capacitance_uF_per_cm2
    na_minf, na_mtau, na_hinf, na_htau = na_rates(s.v_mV, p)
    kv_ninf, kv_ntau = kv_rates(s.v_mV, p)
    km_ninf, km_ntau = km_rates(s.v_mV, p)
    ca_minf, ca_mtau, ca_hinf, ca_htau = ca_rates(s.v_mV, p)
    kca_ninf, kca_ntau = kca_rates(s.cai_mM, p)
    dcai = cad_drive(i["i_ca"], s.cai_mM, p)
    return Derivatives(
        dv_mV_per_ms=dv,
        dm_na_per_ms=(na_minf - s.m_na) / na_mtau,
        dh_na_per_ms=(na_hinf - s.h_na) / na_htau,
        dn_kv_per_ms=(kv_ninf - s.n_kv) / kv_ntau,
        dn_km_per_ms=(km_ninf - s.n_km) / km_ntau,
        dm_ca_per_ms=(ca_minf - s.m_ca) / ca_mtau,
        dh_ca_per_ms=(ca_hinf - s.h_ca) / ca_htau,
        dn_kca_per_ms=(kca_ninf - s.n_kca) / kca_ntau,
        dcai_mM_per_ms=dcai,
    )


def advance_state(state: NeuronState, d: Derivatives, factor: float) -> NeuronState:
    return NeuronState(
        state.v_mV + d.dv_mV_per_ms * factor,
        state.m_na + d.dm_na_per_ms * factor,
        state.h_na + d.dh_na_per_ms * factor,
        state.n_kv + d.dn_kv_per_ms * factor,
        state.n_km + d.dn_km_per_ms * factor,
        state.m_ca + d.dm_ca_per_ms * factor,
        state.h_ca + d.dh_ca_per_ms * factor,
        state.n_kca + d.dn_kca_per_ms * factor,
        state.cai_mM + d.dcai_mM_per_ms * factor,
    )


def rk4_step(
    state: NeuronState,
    injected_current_mA_per_cm2: float,
    p: ReferenceParameters = REFERENCE_PARAMETERS,
) -> NeuronState:
    dt = p.dt_ms
    k1 = derivatives(state, injected_current_mA_per_cm2, p)
    k2 = derivatives(advance_state(state, k1, dt / 2.0), injected_current_mA_per_cm2, p)
    k3 = derivatives(advance_state(state, k2, dt / 2.0), injected_current_mA_per_cm2, p)
    k4 = derivatives(advance_state(state, k3, dt), injected_current_mA_per_cm2, p)

    def value(initial: float, a: float, b: float, c: float, d: float) -> float:
        return initial + (dt / 6.0) * (a + 2.0 * b + 2.0 * c + d)

    return clamp_state(
        NeuronState(
            value(
                state.v_mV,
                k1.dv_mV_per_ms,
                k2.dv_mV_per_ms,
                k3.dv_mV_per_ms,
                k4.dv_mV_per_ms,
            ),
            value(
                state.m_na,
                k1.dm_na_per_ms,
                k2.dm_na_per_ms,
                k3.dm_na_per_ms,
                k4.dm_na_per_ms,
            ),
            value(
                state.h_na,
                k1.dh_na_per_ms,
                k2.dh_na_per_ms,
                k3.dh_na_per_ms,
                k4.dh_na_per_ms,
            ),
            value(
                state.n_kv,
                k1.dn_kv_per_ms,
                k2.dn_kv_per_ms,
                k3.dn_kv_per_ms,
                k4.dn_kv_per_ms,
            ),
            value(
                state.n_km,
                k1.dn_km_per_ms,
                k2.dn_km_per_ms,
                k3.dn_km_per_ms,
                k4.dn_km_per_ms,
            ),
            value(
                state.m_ca,
                k1.dm_ca_per_ms,
                k2.dm_ca_per_ms,
                k3.dm_ca_per_ms,
                k4.dm_ca_per_ms,
            ),
            value(
                state.h_ca,
                k1.dh_ca_per_ms,
                k2.dh_ca_per_ms,
                k3.dh_ca_per_ms,
                k4.dh_ca_per_ms,
            ),
            value(
                state.n_kca,
                k1.dn_kca_per_ms,
                k2.dn_kca_per_ms,
                k3.dn_kca_per_ms,
                k4.dn_kca_per_ms,
            ),
            max(
                p.ca_cainf_mM,
                value(
                    state.cai_mM,
                    k1.dcai_mM_per_ms,
                    k2.dcai_mM_per_ms,
                    k3.dcai_mM_per_ms,
                    k4.dcai_mM_per_ms,
                ),
            ),
        )
    )


def na_rates(v: float, p: ReferenceParameters):
    vm = v + p.na_vshift_mV
    a = p.na_Ra_per_ms * p.na_qa_mV * _efun((p.na_tha_mV - vm) / p.na_qa_mV)
    b = p.na_Rb_per_ms * p.na_qa_mV * _efun((vm - p.na_tha_mV) / p.na_qa_mV)
    mtau = 1.0 / temperature_adjustment(p) / (a + b)
    minf = a / (a + b)
    a = p.na_Rd_per_ms * p.na_qi_mV * _efun((p.na_thi1_mV - vm) / p.na_qi_mV)
    b = p.na_Rg_per_ms * p.na_qi_mV * _efun((vm - p.na_thi2_mV) / p.na_qi_mV)
    htau = 1.0 / temperature_adjustment(p) / (a + b)
    hinf = 1.0 / (1.0 + exp((vm - p.na_thinf_mV) / p.na_qinf_mV))
    return minf, mtau, hinf, htau


def kv_rates(v: float, p: ReferenceParameters):
    a = p.kv_Ra_per_ms * p.kv_qa_mV * _efun(-(v - p.kv_tha_mV) / p.kv_qa_mV)
    b = p.kv_Rb_per_ms * p.kv_qa_mV * _efun((v - p.kv_tha_mV) / p.kv_qa_mV)
    tau = 1.0 / temperature_adjustment(p) / (a + b)
    return a / (a + b), tau


def km_rates(v: float, p: ReferenceParameters):
    a = p.km_Ra_per_ms * p.km_qa_mV * _efun(-(v - p.km_tha_mV) / p.km_qa_mV)
    b = p.km_Rb_per_ms * p.km_qa_mV * _efun((v - p.km_tha_mV) / p.km_qa_mV)
    tau = 1.0 / temperature_adjustment(p) / (a + b)
    return a / (a + b), tau


def ca_rates(v: float, p: ReferenceParameters):
    vm = v + p.ca_vshift_mV
    a = 0.209 * _efun(-(27.0 + vm) / 3.8)
    b = 0.94 * exp((-75.0 - vm) / 17.0)
    mtau = 1.0 / temperature_adjustment(p) / (a + b)
    minf = a / (a + b)
    a = 0.000457 * exp((-13.0 - vm) / 50.0)
    b = 0.0065 / (exp((-vm - 15.0) / 28.0) + 1.0)
    htau = 1.0 / temperature_adjustment(p) / (a + b)
    return minf, mtau, a / (a + b), htau


def kca_rates(cai: float, p: ReferenceParameters):
    effective = max(cai, 0.0)
    a = p.kca_Ra_per_ms * effective**p.kca_caix
    b = p.kca_Rb_per_ms
    tau = 1.0 / temperature_adjustment(p) / (a + b)
    return a / (a + b), tau


def cad_drive(ica: float, cai: float, p: ReferenceParameters) -> float:
    drive = -10000.0 * ica / (2.0 * FARADAY_C_PER_MOL * p.ca_depth_um)
    if drive <= 0.0:
        drive = 0.0
    return drive + (p.ca_cainf_mM - cai) / p.ca_taur_ms


def temperature_adjustment(p: ReferenceParameters) -> float:
    return p.q10 ** ((p.celsius_c - p.reference_temperature_c) / 10.0)


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))
