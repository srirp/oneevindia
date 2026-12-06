"""
Connector normalization utilities for OneEV India.
Maps various source connector labels to standardized connector codes.
"""

# Standardized connector codes
CONNECTOR_CODES = {
    # DC Fast Charging
    "CCS2": "CCS2",
    "CCS 2": "CCS2",
    "CCS_COMBO_2": "CCS2",
    "CCS_COMBO_II": "CCS2",
    "CCS": "CCS2",  # Default to CCS2 for India

    "CHADEMO": "CHAdeMO",
    "CHADEMO_1": "CHAdeMO",
    "CHA_DE_MO": "CHAdeMO",

    "BHARAT_DC_001": "Bharat DC-001",
    "BHARAT_DC": "Bharat DC-001",
    "DC_001": "Bharat DC-001",
    "BHARAT_DC_001_15KW": "Bharat DC-001",
    "BHARAT_DC_001_30KW": "Bharat DC-001",
    "BHARAT_DC_001_50KW": "Bharat DC-001",

    "GB_T": "GB/T",
    "GB_T_DC": "GB/T",

    # AC Charging
    "TYPE_2": "Type 2",
    "TYPE_2_AC": "Type 2",
    "IEC_62196_TYPE_2": "Type 2",
    "MENNEKES": "Type 2",

    "TYPE_1": "Type 1",
    "TYPE_1_AC": "Type 1",
    "SAE_J1772": "Type 1",
    "J1772": "Type 1",

    "BHARAT_AC_001": "Bharat AC-001",
    "BHARAT_AC": "Bharat AC-001",
    "AC_001": "Bharat AC-001",
    "BHARAT_AC_001_3KW": "Bharat AC-001",
    "BHARAT_AC_001_7KW": "Bharat AC-001",
    "BHARAT_AC_001_10KW": "Bharat AC-001",
    "BHARAT_AC_001_15KW": "Bharat AC-001",

    "GB_T_AC": "GB/T AC",
    "GB_T_AC_3PHASE": "GB/T AC",

    # Light EV Connectors
    "LIGHT_EV_AC": "Light EV AC",
    "LEV_AC": "Light EV AC",
    "LIGHT_EV_DC": "Light EV DC",
    "LEV_DC": "Light EV DC",

    # Legacy / Other
    "BS_1363": "BS 1363 (Domestic)",
    "INDUSTRIAL_BLUE": "IEC 60309 (Blue)",
    "INDUSTRIAL_RED": "IEC 60309 (Red)",
    "NEMA_5_15": "NEMA 5-15",
    "NEMA_14_50": "NEMA 14-50",
}

# Connector power type mapping
CONNECTOR_POWER_TYPE = {
    "CCS2": "DC",
    "CHAdeMO": "DC",
    "Bharat DC-001": "DC",
    "GB/T": "DC",
    "Type 2": "AC",
    "Type 1": "AC",
    "Bharat AC-001": "AC",
    "GB/T AC": "AC",
    "Light EV AC": "AC",
    "Light EV DC": "DC",
    "BS 1363 (Domestic)": "AC",
    "IEC 60309 (Blue)": "AC",
    "IEC 60309 (Red)": "AC",
    "NEMA 5-15": "AC",
    "NEMA 14-50": "AC",
}

# Typical max power ranges by connector (kW)
CONNECTOR_POWER_RANGES = {
    "CCS2": (25, 350),
    "CHAdeMO": (20, 100),
    "Bharat DC-001": (10, 50),
    "GB/T": (20, 250),
    "Type 2": (3.7, 43),
    "Type 1": (3.7, 7.4),
    "Bharat AC-001": (3.3, 15),
    "GB/T AC": (3.7, 11),
    "Light EV AC": (0.5, 3.3),
    "Light EV DC": (1, 10),
    "BS 1363 (Domestic)": (2.3, 3.7),
    "IEC 60309 (Blue)": (3.7, 16),
    "IEC 60309 (Red)": (11, 43),
    "NEMA 5-15": (1.4, 1.8),
    "NEMA 14-50": (9.6, 12),
}


def normalize_connector_type(source_label: str) -> str:
    """
    Normalize a source connector label to standard code.

    Args:
        source_label: Original connector type from data source

    Returns:
        Normalized connector code (or original if unknown)
    """
    if not source_label:
        return "Unknown"

    # Clean and uppercase for matching
    cleaned = source_label.strip().upper().replace(" ", "_").replace("-", "_")

    # Whitespace-only or empty after cleaning
    if not cleaned:
        return "Unknown"

    # Try exact match first
    if cleaned in CONNECTOR_CODES:
        return CONNECTOR_CODES[cleaned]

    # Try partial matches for common patterns
    for key, value in CONNECTOR_CODES.items():
        if key in cleaned or cleaned in key:
            return value

    # Return original if no match found
    return source_label


def get_connector_power_type(normalised_connector: str) -> str:
    """Get power type (AC/DC) for a normalized connector."""
    return CONNECTOR_POWER_TYPE.get(normalised_connector, "UNKNOWN")


def get_connector_power_range(normalised_connector: str) -> tuple:
    """Get typical power range (min_kW, max_kW) for a connector."""
    return CONNECTOR_POWER_RANGES.get(normalised_connector, (0, 0))


def is_dc_connector(normalised_connector: str) -> bool:
    """Check if connector is DC type."""
    return get_connector_power_type(normalised_connector) == "DC"


def is_ac_connector(normalised_connector: str) -> bool:
    """Check if connector is AC type."""
    return get_connector_power_type(normalised_connector) == "AC"


# All known normalized connector types for reference
ALL_CONNECTOR_TYPES = sorted(list(set(CONNECTOR_CODES.values())))
