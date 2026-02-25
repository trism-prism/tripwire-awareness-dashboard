import pytest

from tripwire.fips import country_name
from tripwire.gdelt.cameo import event_description


def test_fips_names_are_fips_not_iso():
    assert country_name("UP") == "Ukraine"  # ISO would be UA
    assert country_name("US") == "United States"
    assert country_name("GM") == "Germany"  # ISO would be DE


def test_fips_codes_missing_from_gdelt_file_are_supplied():
    assert country_name("RB") == "Serbia"
    assert "Ocean" in country_name("OC")


def test_unknown_or_missing_country():
    assert country_name("ZZ") == "ZZ"
    assert country_name(None) == "Unknown"
    assert country_name("") == "Unknown"


@pytest.mark.parametrize(
    "code, expected",
    [
        pytest.param("010", "Make statement, not specified below", id="exact-leading-zero"),
        pytest.param("14", "PROTEST", id="exact-two-digit"),
        # 1213 is in GDELT's event data but not in its lookup file; 121 is.
        pytest.param(
            "1213", event_description("121") + " (general)", id="missing-falls-back-to-parent"
        ),
        pytest.param("---", "Unknown event type", id="garbage-dashes"),
        pytest.param(None, "Unknown event type", id="garbage-none"),
        pytest.param("", "Unknown event type", id="garbage-empty"),
        pytest.param(float("nan"), "Unknown event type", id="pandas-missing-nan"),
    ],
)
def test_cameo_event_description(code, expected):
    assert event_description(code) == expected
