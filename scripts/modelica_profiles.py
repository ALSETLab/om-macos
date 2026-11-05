"""Recorded source profiles shared by the native macOS acceptance runners."""
import hashlib
import json
from pathlib import Path

OPENIPSL_PINS = {
    "3.2.0-dev": "9a595ebfe42696650108dbaa47b112cf7afb24e1",
    "3.1.0": "0ee96c3bcf71330916fbaba60a82eeaac5e1ffb5",
}
MSL_PIN = "bbdadca3e90d73e42b9c86e184e8a5fb2a8120a8"


def validate_libraries(directory, version):
    directory = Path(directory).expanduser().resolve()
    expected = {f"OpenIPSL {version}": OPENIPSL_PINS[version],
                **{f"{name} 4.0.0+maint.om": MSL_PIN
                   for name in ("Modelica", "ModelicaServices", "Complex")}}
    metadata = {}
    for name, sha in expected.items():
        metadata[name] = json.loads((directory/name/"openmodelica.metadata.json").read_text())
        if metadata[name].get("sha") != sha:
            raise ValueError(f"Library revision changed: {name}; rebaseline explicitly")
    return metadata


def render_fixture(source, destination, version):
    """Select the version in fresh fixture copies; leave equations/criteria intact."""
    source, destination = Path(source), Path(destination)
    text = source.read_text()
    selected = text.replace('OpenIPSL,{"3.2.0-dev"}', f'OpenIPSL,{{"{version}"}}')
    selected = selected.replace('OpenIPSL(version="3.2.0-dev")', f'OpenIPSL(version="{version}")')
    destination.write_text(selected)
    return {"source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "rendered_sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
            "openipsl_version": version}
