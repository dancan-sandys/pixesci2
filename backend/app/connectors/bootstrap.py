"""Connector bootstrap — instantiates and registers all connectors.

Called once on FastAPI startup. Every connector here is registered into the
in-memory registry. The /api/v1/connectors/scan endpoint re-runs availability
checks and updates the DB table.
"""

from __future__ import annotations

from loguru import logger

from app.connectors.registry import register

# Tier 1 — Native API
from app.connectors.tier1_api.elab import ElabFTWConnector
from app.connectors.tier1_api.generic_rest import GenericRESTConnector
from app.connectors.tier1_api.ovito_connector import OVITOConnector

# Tier 2 — CLI/Headless
from app.connectors.tier2_cli.cellprofiler import CellProfilerConnector
from app.connectors.tier2_cli.fastqc import BWAConnector, FastQCConnector, GATKConnector, TrimmomaticConnector
from app.connectors.tier2_cli.imagej import ImageJConnector
from app.connectors.tier2_cli.lammps import LAMMPSConnector
from app.connectors.tier2_cli.maxquant import MaxQuantConnector

# Tier 4 — RPA
from app.connectors.tier4_rpa.tissuefaxs import TissueFAXSConnector


def bootstrap_connectors() -> None:
    connectors = [
        # Tier 1
        ElabFTWConnector(),
        GenericRESTConnector(),
        OVITOConnector(),
        # Tier 2
        ImageJConnector(),
        CellProfilerConnector(),
        LAMMPSConnector(),
        MaxQuantConnector(),
        FastQCConnector(),
        TrimmomaticConnector(),
        BWAConnector(),
        GATKConnector(),
        # Tier 4
        TissueFAXSConnector(),
    ]

    for connector in connectors:
        register(connector)

    logger.info(f"Connectors registered: {[c.name for c in connectors]}")
